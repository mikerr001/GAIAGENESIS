"""Repository-native metadata discovery and retrieval for approved research datasets."""
from __future__ import annotations

import hashlib
import fnmatch
import json
import os
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.research.dataset_ingestion import _is_signed_s3_url, verify_retrieval_manifest

REPOSITORY_HOSTS = {"zenodo.org", "api.figshare.com", "ndownloader.figshare.com", "data.openei.org"}
USER_AGENT = "GAIAGENESIS-ResearchDataIngest/0.1 (+https://github.com/mikerr001/GAIAGENESIS)"


class _RepositoryRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        previous = urlparse(req.full_url).hostname
        host = urlparse(newurl).hostname
        if host not in REPOSITORY_HOSTS and not (previous in REPOSITORY_HOSTS and _is_signed_s3_url(newurl)):
            raise ModelInputError(f"Research repository redirect host is not allow-listed: {host}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _json_request(url: str, timeout: float) -> dict:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in REPOSITORY_HOSTS:
        raise ModelInputError("Repository metadata URL must use an allow-listed HTTPS host.")
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with build_opener(_RepositoryRedirects()).open(request, timeout=timeout) as response:
            final_url = response.geturl()
            final_host = urlparse(final_url).hostname
            if final_host not in REPOSITORY_HOSTS and not _is_signed_s3_url(final_url):
                raise ModelInputError(f"Repository metadata response host is not allow-listed: {final_host}")
            payload = response.read(5 * 1024 * 1024 + 1)
        if len(payload) > 5 * 1024 * 1024:
            raise ModelInputError("Repository metadata response exceeds the 5 MiB limit.")
        result = json.loads(payload.decode("utf-8"))
    except (OSError, URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ModelInputError(f"Repository metadata request failed: {exc}") from exc
    if not isinstance(result, dict):
        raise ModelInputError("Repository metadata response must be a JSON object.")
    return result


def _license_label(value) -> str:
    if isinstance(value, dict):
        return str(value.get("id") or value.get("name") or value.get("value") or "UNSPECIFIED")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return "UNSPECIFIED"


def inspect_zenodo_record(record_id: str, *, timeout: float = 30.0) -> dict:
    if not isinstance(record_id, str) or not record_id.isdigit():
        raise ModelInputError("Zenodo record_id must contain digits only.")
    record = _json_request(f"https://zenodo.org/api/records/{record_id}", timeout)
    metadata = record.get("metadata", {})
    files = record.get("files", [])
    if not isinstance(metadata, dict) or not isinstance(files, list):
        raise ModelInputError("Zenodo record metadata has an unexpected structure.")
    normalized_files = []
    for item in files:
        if not isinstance(item, dict):
            continue
        key = item.get("key")
        links = item.get("links") or {}
        download_url = links.get("download") or links.get("self")
        if not isinstance(key, str) or not isinstance(download_url, str):
            continue
        normalized_files.append({
            "file_name": key,
            "size": item.get("size"),
            "checksum": item.get("checksum"),
            "download_url": download_url,
        })
    return {
        "provider": "ZENODO",
        "record_id": record_id,
        "title": metadata.get("title"),
        "doi": record.get("doi") or metadata.get("doi"),
        "license": _license_label(metadata.get("license")),
        "creators": metadata.get("creators", []),
        "source_url": f"https://zenodo.org/records/{record_id}",
        "files": normalized_files,
    }


def inspect_figshare_article(article_id: str, *, timeout: float = 30.0) -> dict:
    if not isinstance(article_id, str) or not article_id.isdigit():
        raise ModelInputError("Figshare article_id must contain digits only.")
    record = _json_request(f"https://api.figshare.com/v2/articles/{article_id}", timeout)
    files = record.get("files", [])
    if not isinstance(files, list):
        raise ModelInputError("Figshare article files field has an unexpected structure.")
    normalized_files = []
    for item in files:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        download_url = item.get("download_url")
        if not isinstance(name, str) or not isinstance(download_url, str):
            continue
        normalized_files.append({
            "file_name": name,
            "size": item.get("size"),
            "checksum": item.get("supplied_md5"),
            "download_url": download_url,
            "file_id": item.get("id"),
        })
    return {
        "provider": "FIGSHARE",
        "article_id": article_id,
        "title": record.get("title"),
        "doi": record.get("doi"),
        "license": _license_label(record.get("license")),
        "creators": record.get("authors", []),
        "source_url": record.get("url_public_html") or f"https://api.figshare.com/articles/{article_id}",
        "files": normalized_files,
    }


def _download_repository_file(source: dict, destination: Path, *, timeout: float, max_bytes: int) -> dict:
    parsed = urlparse(source["download_url"])
    if parsed.scheme != "https" or parsed.hostname not in REPOSITORY_HOSTS:
        raise ModelInputError(f"File URL is not on an allow-listed repository host: {parsed.hostname}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink() or destination.parent.is_symlink():
        raise ModelInputError(f"Refusing symlink in repository data path: {destination}")
    if destination.exists():
        payload = destination.read_bytes()
        return {
            "file_name": destination.name,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "status": "ALREADY_PRESENT_NOT_OVERWRITTEN",
            "path": str(destination),
        }
    request = Request(source["download_url"], headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    digest = hashlib.sha256()
    md5 = hashlib.md5()
    total = 0
    temporary = None
    try:
        with build_opener(_RepositoryRedirects()).open(request, timeout=timeout) as response:
            final_url = response.geturl()
            final_host = urlparse(final_url).hostname
            if final_host not in REPOSITORY_HOSTS and not _is_signed_s3_url(final_url):
                raise ModelInputError(f"Research file response host is not allow-listed: {final_host}")
            declared = response.headers.get("Content-Length")
            if declared and int(declared) > max_bytes:
                raise ModelInputError(f"{source['file_name']} exceeds the {max_bytes}-byte limit.")
            with tempfile.NamedTemporaryFile("wb", prefix=destination.name + ".", suffix=".part", dir=destination.parent, delete=False) as handle:
                temporary = Path(handle.name)
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > max_bytes:
                        raise ModelInputError(f"{source['file_name']} exceeds the {max_bytes}-byte limit.")
                    digest.update(chunk)
                    md5.update(chunk)
                    handle.write(chunk)
        if total == 0:
            raise ModelInputError(f"{source['file_name']} returned an empty file.")
        expected = source.get("expected_md5")
        if expected and md5.hexdigest().lower() != expected.lower():
            raise ModelInputError(f"MD5 checksum mismatch for {source['file_name']}.")
        os.replace(temporary, destination)
        temporary = None
    except (OSError, URLError, TimeoutError, ValueError) as exc:
        raise ModelInputError(f"Repository file download failed for {source['file_name']}: {exc}") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return {
        "file_name": destination.name,
        "bytes": total,
        "sha256": digest.hexdigest(),
        "provider_md5": md5.hexdigest(),
        "status": "DOWNLOADED_RAW_UNMODIFIED",
        "path": str(destination),
    }


def _fetch_record_files(
    metadata: dict,
    selected_files: list[str],
    *,
    output_dir: str | Path,
    timeout: float,
    max_bytes: int,
    organism: str,
    data_role: str,
    limitations: list[str],
    max_total_bytes: int | None = None,
) -> dict:
    if not selected_files or any(not isinstance(name, str) or Path(name).name != name for name in selected_files):
        raise ModelInputError("Specify one or more exact plain filenames; directory paths are not accepted.")
    if len(set(selected_files)) != len(selected_files):
        raise ModelInputError("Selected repository filenames must be unique.")
    available = {item["file_name"]: item for item in metadata["files"]}
    missing = sorted(set(selected_files) - set(available))
    if missing:
        raise ModelInputError("Requested files are absent from repository record: " + ", ".join(missing))
    estimated_total = sum(int(available[name].get("size_bytes_estimate") or 0) for name in selected_files)
    if max_total_bytes is not None and estimated_total > max_total_bytes:
        raise ModelInputError(
            f"Selected repository files estimate {estimated_total} bytes, exceeding the {max_total_bytes}-byte batch budget."
        )
    root = Path(output_dir)
    if root.exists() and root.is_symlink():
        raise ModelInputError("Research data output directory must not be a symlink.")
    root.mkdir(parents=True, exist_ok=True)
    dataset_id = f"{metadata['provider']}-{metadata.get('record_id') or metadata.get('article_id')}"
    dataset_dir = root / dataset_id
    if dataset_dir.exists() and dataset_dir.is_symlink():
        raise ModelInputError("Repository dataset directory must not be a symlink.")
    dataset_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "retrieval_manifest.json"
    existing = None
    existing_files = {}
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        verify_retrieval_manifest(root)
        existing_files = {
            (item["dataset_id"], item["file_name"]): item
            for item in existing.get("records", [])
        }
    new_records = []
    newly_downloaded_paths = []
    actual_total = 0
    for name in selected_files:
        item = available[name]
        expected_md5 = None
        checksum = item.get("checksum")
        if isinstance(checksum, str) and checksum.lower().startswith("md5:"):
            expected_md5 = checksum.split(":", 1)[1]
        elif isinstance(checksum, str) and len(checksum) == 32:
            expected_md5 = checksum
        source = {
            "file_name": name,
            "download_url": item["download_url"],
            "expected_md5": expected_md5,
        }
        key = (dataset_id, name)
        if key in existing_files:
            record = existing_files[key]
            new_records.append(record)
            actual_total += int(record.get("bytes") or 0)
            continue
        target = dataset_dir / name
        result = _download_repository_file(source, target, timeout=timeout, max_bytes=max_bytes)
        actual_total += int(result.get("bytes") or 0)
        if result.get("status") == "DOWNLOADED_RAW_UNMODIFIED":
            newly_downloaded_paths.append(target)
        new_records.append({
            "dataset_id": dataset_id,
            **result,
            "title": metadata["title"],
            "doi": metadata.get("doi") or "UNSPECIFIED",
            "license": metadata.get("license") or "UNSPECIFIED",
            "organism": organism,
            "source_url": metadata["source_url"],
            "download_url": item["download_url"],
            "data_role": data_role,
            "limitations": limitations,
            "provider_checksum": checksum,
            "provider_size_bytes_estimate": item.get("size_bytes_estimate"),
            "provider_size_display": item.get("size_display"),
        })
        if max_total_bytes is not None and actual_total > max_total_bytes:
            for path in newly_downloaded_paths:
                path.unlink(missing_ok=True)
            raise ModelInputError(
                f"Downloaded repository files total {actual_total} bytes, exceeding the {max_total_bytes}-byte batch budget; new files removed."
            )
    if existing is not None and all((dataset_id, name) in existing_files for name in selected_files):
        return {"status": "EXISTING_RAW_ARCHIVE_REVERIFIED_NO_CHANGES", "records": new_records, "manifest_path": str(manifest_path)}
    provenance = existing or {
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_data_policy": "PRESERVE_SOURCE_BYTES_NO_PREPROCESSING",
        "records": [],
        "interpretation": "Retrieval provenance only; no quality-control, calibration or validation claim.",
    }
    current = {
        (item["dataset_id"], item["file_name"]): item
        for item in provenance.get("records", [])
    }
    for item in new_records:
        current[(item["dataset_id"], item["file_name"])] = item
    provenance["records"] = list(current.values())
    provenance["retrieved_at_utc"] = datetime.now(timezone.utc).isoformat()
    temporary = manifest_path.with_suffix(".json.part")
    temporary.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, manifest_path)
    return {"status": "RAW_DATA_RETRIEVED_OR_EXTENDED", "records": new_records, "manifest_path": str(manifest_path)}



OPENEI_UFS2_FILES = [
    ("pondoperationandharvestsummarydatadefinitions.pdf", 141390, "141.39 kB"),
    ("summary.combined.apr032014.ka32.csv", 1460000, "1.46 MB"),
    ("harvestdatadefinitions.pdf", 82670, "82.67 kB"),
    ("harvestdata.apr032014.ka32.csv", 50940, "50.94 kB"),
    ("instrumentationdatadefinitions.pdf", 80050, "80.05 kB"),
    ("instrumentation.apr032014.ka32.csv", 13280000, "13.28 MB"),
    ("instrumentationaveragedatadefinitions.pdf", 81010, "81.01 kB"),
    ("instrumentation.daily.apr032014.ka32.csv", 128850, "128.85 kB"),
    ("weatherdatadefinitions.pdf", 78590, "78.59 kB"),
    ("weather.apr032014.ka32.csv", 1590000, "1.59 MB"),
    ("weatherdailyaveragedatadefinitions.pdf", 79260, "79.26 kB"),
    ("weather.daily.apr032014.ka32.csv", 16550, "16.55 kB"),
    ("compositionaldatadefinitions.pdf", 80890, "80.89 kB"),
    ("atp3ufs2composition.csv", 24540, "24.54 kB"),
]


def fetch_openei_ufs2(
    *,
    output_dir: str | Path = "data/raw/research",
    timeout: float = 60.0,
    max_file_bytes: int = 15_000_000,
    max_total_bytes: int = 18_000_000,
) -> dict:
    """Fetch the exact 14-file, CC BY 4.0 ATP3 UFS-2 OpenEI submission."""
    files = [
        {
            "file_name": name,
            "download_url": f"https://data.openei.org/files/689/{name}",
            "checksum": None,
            "size_bytes_estimate": size,
            "size_display": display,
        }
        for name, size, display in OPENEI_UFS2_FILES
    ]
    metadata = {
        "provider": "OPENEI",
        "record_id": "689",
        "title": "Unified Field Study 2 (UFS-2)",
        "doi": "UNSPECIFIED",
        "license": "CC-BY-4.0",
        "source_url": "https://data.openei.org/submissions/689",
        "files": files,
    }
    return _fetch_record_files(
        metadata,
        [item["file_name"] for item in files],
        output_dir=output_dir,
        timeout=timeout,
        max_bytes=max_file_bytes,
        organism="Nannochloropsis oceanica KA32",
        data_role="ATP3 UFS-2 outdoor-pond harvest, biomass composition, operation, instrumentation and weather",
        limitations=[
            "Open outdoor ponds are process analogues, not underwater photobioreactor calibration.",
            "The PAR sensor was connected to only one pond.",
            "Compositional values are averaged over technical replicates; some values are missing after QC.",
            "Provider-derived N/P supplied/utilized/efficiency fields require independent reconstruction from dosing, volume, dilution, sampling and harvest records.",
            "OEDI lists file sizes but no per-file provider checksum; local SHA-256 and byte counts are recorded.",
        ],
        max_total_bytes=max_total_bytes,
    )


def inspect_zenodo_archive_members(
    record_id: str,
    archive_name: str,
    *,
    timeout: float = 180.0,
    max_archive_bytes: int = 1_000_000_000,
) -> dict:
    """Download, checksum and inventory a ZIP without extracting its contents."""
    if not isinstance(archive_name, str) or Path(archive_name).name != archive_name:
        raise ModelInputError("archive_name must be a plain filename.")
    if max_archive_bytes < 1:
        raise ModelInputError("max_archive_bytes must be positive.")
    metadata = inspect_zenodo_record(record_id, timeout=timeout)
    archives = [item for item in metadata["files"] if item["file_name"] == archive_name]
    if len(archives) != 1:
        raise ModelInputError(f"Zenodo record does not contain exactly one {archive_name!r} file.")
    archive_record = archives[0]
    checksum = archive_record.get("checksum")
    expected_md5 = (
        checksum.split(":", 1)[1]
        if isinstance(checksum, str) and checksum.lower().startswith("md5:")
        else None
    )
    with tempfile.TemporaryDirectory(prefix=f"gaiagenesis-zenodo-inventory-{record_id}-") as temporary_dir:
        archive_path = Path(temporary_dir) / archive_name
        receipt = _download_repository_file(
            {
                "file_name": archive_name,
                "download_url": archive_record["download_url"],
                "expected_md5": expected_md5,
            },
            archive_path,
            timeout=timeout,
            max_bytes=max_archive_bytes,
        )
        try:
            members = []
            with zipfile.ZipFile(archive_path, "r") as archive:
                for info in archive.infolist():
                    posix_path = PurePosixPath(info.filename)
                    windows_path = PureWindowsPath(info.filename)
                    if (
                        posix_path.is_absolute()
                        or windows_path.is_absolute()
                        or ".." in posix_path.parts
                        or ".." in windows_path.parts
                    ):
                        raise ModelInputError(f"Unsafe ZIP member path: {info.filename!r}")
                    mode = (info.external_attr >> 16) & 0o170000
                    if mode == 0o120000:
                        raise ModelInputError(f"ZIP symbolic-link member is not admitted: {info.filename!r}")
                    members.append({
                        "path": info.filename,
                        "size_bytes": info.file_size,
                        "compressed_bytes": info.compress_size,
                        "crc32": f"{info.CRC:08x}",
                        "is_directory": info.is_dir(),
                    })
        except zipfile.BadZipFile as exc:
            raise ModelInputError(f"Zenodo file {archive_name} is not a valid ZIP archive.") from exc
    return {
        "status": "ARCHIVE_INVENTORIED_NOT_EXTRACTED",
        "provider": "ZENODO",
        "record_id": record_id,
        "title": metadata["title"],
        "doi": metadata.get("doi"),
        "license": metadata.get("license"),
        "source_url": metadata["source_url"],
        "archive": {
            "file_name": archive_name,
            "bytes": receipt["bytes"],
            "sha256": receipt["sha256"],
            "provider_md5": receipt.get("provider_md5"),
            "provider_checksum": checksum,
        },
        "member_count": len(members),
        "members": members,
        "interpretation": "Archive inventory only; no member extraction, data QC, calibration or validation claim.",
    }

def fetch_zenodo_archive_members(
    record_id: str,
    archive_name: str,
    member_names: list[str],
    *,
    output_dir: str | Path = "data/raw/research",
    timeout: float = 180.0,
    max_archive_bytes: int = 1_000_000_000,
    max_member_bytes: int = 50 * 1024 * 1024,
    max_selected_files: int = 20,
) -> dict:
    """Download a Zenodo ZIP archive, verify it, and preserve selected member bytes.

    The archive itself stays in a temporary directory; only selected original
    workbook members and a receipt containing archive/member hashes are retained.
    """
    if not isinstance(archive_name, str) or Path(archive_name).name != archive_name:
        raise ModelInputError("archive_name must be a plain filename.")
    if not member_names or any(
        not isinstance(name, str) or Path(name).name != name or "/" in name or "\\" in name
        for name in member_names
    ):
        raise ModelInputError("Specify one or more plain archive member filenames or basename-only wildcard patterns.")
    if len(set(member_names)) != len(member_names):
        raise ModelInputError("Archive member filenames must be unique.")
    if max_archive_bytes < 1 or max_member_bytes < 1:
        raise ModelInputError("Archive and member byte limits must be positive.")
    metadata = inspect_zenodo_record(record_id, timeout=timeout)
    archives = [item for item in metadata["files"] if item["file_name"] == archive_name]
    if len(archives) != 1:
        raise ModelInputError(f"Zenodo record does not contain exactly one {archive_name!r} file.")
    archive_record = archives[0]
    checksum = archive_record.get("checksum")
    expected_md5 = checksum.split(":", 1)[1] if isinstance(checksum, str) and checksum.lower().startswith("md5:") else None
    dataset_id = f"ZENODO-{record_id}"
    root = Path(output_dir)
    if root.exists() and root.is_symlink():
        raise ModelInputError("Research data output directory must not be a symlink.")
    root.mkdir(parents=True, exist_ok=True)
    dataset_dir = root / dataset_id
    if dataset_dir.exists() and dataset_dir.is_symlink():
        raise ModelInputError("Zenodo dataset output directory must not be a symlink.")
    dataset_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "retrieval_manifest.json"
    existing = None
    existing_records = {}
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        verify_retrieval_manifest(root)
        existing_records = {
            (item["dataset_id"], item["file_name"]): item
            for item in existing.get("records", [])
        }
    if expected_md5 is not None and all(
        "*" not in name and "?" not in name for name in member_names
    ) and all(
        (dataset_id, name) in existing_records
        and existing_records[(dataset_id, name)].get("archive_md5") == expected_md5
        for name in member_names
    ):
        return {
            "status": "EXISTING_RAW_ARCHIVE_REVERIFIED_NO_CHANGES",
            "records": [existing_records[(dataset_id, name)] for name in member_names],
            "manifest_path": str(manifest_path),
            "archive_md5": expected_md5,
        }

    with tempfile.TemporaryDirectory(prefix=f"gaiagenesis-zenodo-{record_id}-") as temporary_dir:
        archive_path = Path(temporary_dir) / archive_name
        archive_source = {
            "file_name": archive_name,
            "download_url": archive_record["download_url"],
            "expected_md5": expected_md5,
        }
        archive_receipt = _download_repository_file(
            archive_source, archive_path, timeout=timeout, max_bytes=max_archive_bytes
        )
        try:
            with zipfile.ZipFile(archive_path, "r") as archive:
                member_lookup = {}
                for info in archive.infolist():
                    candidate = Path(info.filename)
                    if candidate.is_absolute() or ".." in candidate.parts or "\\" in info.filename:
                        raise ModelInputError(f"Unsafe ZIP member path: {info.filename!r}")
                    if info.is_dir():
                        continue
                    base = candidate.name
                    if any(fnmatch.fnmatchcase(base, pattern) for pattern in member_names):
                        if base in member_lookup:
                            raise ModelInputError(f"ZIP archive contains duplicate basename {base!r}.")
                        member_lookup[base] = info
                selected_names = sorted(member_lookup)
                missing_patterns = [
                    pattern for pattern in member_names
                    if not any(fnmatch.fnmatchcase(name, pattern) for name in selected_names)
                ]
                if missing_patterns:
                    available = ", ".join(sorted(info.filename for info in archive.infolist() if not info.is_dir())[:80])
                    raise ModelInputError(
                        "Requested workbook member patterns matched no ZIP entries: "
                        + ", ".join(missing_patterns) + f". Available entries (first 80): {available}"
                    )
                if len(selected_names) > max_selected_files:
                    raise ModelInputError(f"Archive selection matched {len(selected_names)} files, above the {max_selected_files}-file limit; narrow the member patterns or explicitly raise the limit.")
                total_uncompressed = 0
                new_records = []
                for name in selected_names:
                    info = member_lookup[name]
                    if info.file_size > max_member_bytes:
                        raise ModelInputError(f"ZIP member {name} exceeds the {max_member_bytes}-byte limit.")
                    total_uncompressed += info.file_size
                    if total_uncompressed > max_member_bytes * len(member_names):
                        raise ModelInputError("Selected ZIP members exceed the combined uncompressed size limit.")
                    target = dataset_dir / name
                    if target.is_symlink():
                        raise ModelInputError(f"Refusing symlink target: {target}")
                    existing_record = existing_records.get((dataset_id, name))
                    if (
                        existing_record is not None
                        and archive_receipt.get("provider_md5") is not None
                        and existing_record.get("archive_md5") == archive_receipt["provider_md5"]
                        and target.is_file()
                    ):
                        new_records.append(existing_record)
                        continue
                    digest = hashlib.sha256()
                    member_md5 = hashlib.md5()
                    written = 0
                    temporary_member = None
                    try:
                        with archive.open(info, "r") as source_stream:
                            with tempfile.NamedTemporaryFile("wb", prefix=name + ".", suffix=".part", dir=dataset_dir, delete=False) as output_stream:
                                temporary_member = Path(output_stream.name)
                                while True:
                                    chunk = source_stream.read(64 * 1024)
                                    if not chunk:
                                        break
                                    written += len(chunk)
                                    if written > max_member_bytes:
                                        raise ModelInputError(f"ZIP member {name} exceeds the extraction limit.")
                                    digest.update(chunk)
                                    member_md5.update(chunk)
                                    output_stream.write(chunk)
                        if written != info.file_size:
                            raise ModelInputError(f"Extracted size mismatch for ZIP member {name}.")
                        os.replace(temporary_member, target)
                        temporary_member = None
                    finally:
                        if temporary_member is not None:
                            temporary_member.unlink(missing_ok=True)
                    new_records.append({
                        "dataset_id": dataset_id,
                        "file_name": name,
                        "bytes": written,
                        "sha256": digest.hexdigest(),
                        "provider_md5": member_md5.hexdigest(),
                        "status": "EXTRACTED_SOURCE_ARCHIVE_MEMBER_UNMODIFIED",
                        "path": str(target),
                        "title": metadata["title"],
                        "doi": metadata.get("doi") or "UNSPECIFIED",
                        "license": metadata.get("license") or "UNSPECIFIED",
                        "organism": "Lactuca sativa var. capitata",
                        "source_url": metadata["source_url"],
                        "download_url": archive_record["download_url"],
                        "data_role": "hydroponic_lettuce_biomass_environment",
                        "archive_file_name": archive_name,
                        "archive_bytes": archive_receipt["bytes"],
                        "archive_sha256": archive_receipt["sha256"],
                        "archive_md5": archive_receipt["provider_md5"],
                        "archive_member_path": info.filename,
                        "archive_member_crc32": f"{info.CRC:08x}",
                        "limitations": [
                            "Only the selected original workbook members are retained; the full image archive is not extracted.",
                            "EC is not ion-specific nutrient uptake.",
                            "One 2024 NFT cultivation cycle; maintain plant identity and repeated-measure structure.",
                        ],
                    })
        except zipfile.BadZipFile as exc:
            raise ModelInputError(f"Zenodo file {archive_name} is not a valid ZIP archive.") from exc

    provenance = existing or {
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_data_policy": "PRESERVE_SOURCE_BYTES_NO_PREPROCESSING",
        "records": [],
        "interpretation": "Retrieval provenance only; no quality-control, calibration or validation claim.",
    }
    current = {(item["dataset_id"], item["file_name"]): item for item in provenance.get("records", [])}
    for record in new_records:
        current[(record["dataset_id"], record["file_name"])] = record
    provenance["records"] = list(current.values())
    provenance["retrieved_at_utc"] = datetime.now(timezone.utc).isoformat()
    temporary_manifest = manifest_path.with_suffix(".json.part")
    temporary_manifest.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary_manifest, manifest_path)
    return {"status": "RAW_DATA_RETRIEVED_OR_EXTENDED", "records": new_records, "manifest_path": str(manifest_path)}


def fetch_zenodo_files(
    record_id: str,
    file_names: list[str],
    *,
    output_dir: str | Path = "data/raw/research",
    timeout: float = 60.0,
    max_bytes: int = 20 * 1024 * 1024,
) -> dict:
    metadata = inspect_zenodo_record(record_id, timeout=timeout)
    return _fetch_record_files(
        metadata, file_names, output_dir=output_dir, timeout=timeout, max_bytes=max_bytes,
        organism="Lactuca sativa var. capitata",
        data_role="hydroponic_lettuce_biomass_environment",
        limitations=[
            "Single 2024 NFT cultivation cycle; maintain plant identity and repeated-measure structure.",
            "Electrical conductivity is not ion-specific nutrient uptake.",
            "Do not infer oxygen transfer or algal physiology from crop data.",
        ],
    )


def fetch_figshare_files(
    article_id: str,
    file_names: list[str],
    *,
    output_dir: str | Path = "data/raw/research",
    timeout: float = 60.0,
    max_bytes: int = 20 * 1024 * 1024,
) -> dict:
    metadata = inspect_figshare_article(article_id, timeout=timeout)
    return _fetch_record_files(
        metadata, file_names, output_dir=output_dir, timeout=timeout, max_bytes=max_bytes,
        organism="Bibb lettuce (Lactuca sativa)",
        data_role="hydroponic_bibb_lettuce_npk_response",
        limitations=[
            "Preserve true biological replicates and pseudo-replicate hierarchy.",
            "Maintain treatment, batch, timepoint and workbook-sheet provenance.",
            "This is a crop-specific controlled-environment dataset, not a Kenyan ASAL field validation dataset.",
        ],
    )
