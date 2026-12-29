"""Repository-native metadata discovery and retrieval for approved research datasets."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.research.dataset_ingestion import _is_signed_s3_url, verify_retrieval_manifest

REPOSITORY_HOSTS = {"zenodo.org", "api.figshare.com", "ndownloader.figshare.com"}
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
) -> dict:
    if not selected_files or any(not isinstance(name, str) or Path(name).name != name for name in selected_files):
        raise ModelInputError("Specify one or more exact plain filenames; directory paths are not accepted.")
    if len(set(selected_files)) != len(selected_files):
        raise ModelInputError("Selected repository filenames must be unique.")
    available = {item["file_name"]: item for item in metadata["files"]}
    missing = sorted(set(selected_files) - set(available))
    if missing:
        raise ModelInputError("Requested files are absent from repository record: " + ", ".join(missing))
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
            new_records.append(existing_files[key])
            continue
        target = dataset_dir / name
        result = _download_repository_file(source, target, timeout=timeout, max_bytes=max_bytes)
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
        })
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
