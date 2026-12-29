"""Traceable, allow-listed retrieval of approved public research datasets.

Raw files are preserved byte-for-byte. This module does not preprocess, calibrate,
or assert biological applicability; it records retrieval provenance only.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from gaiagenesis.core.errors import ModelInputError

ALLOWED_HOSTS = {"datadocs.bco-dmo.org"}
ALLOWED_SOURCE_HOSTS = {"www.bco-dmo.org", "bco-dmo.org"}
SIGNED_DOWNLOAD_HOSTS = {"s3.us-east-1.amazonaws.com"}


def _is_signed_s3_url(url: str) -> bool:
    parsed = urlparse(url)
    query = parse_qs(parsed.query)
    return (
        parsed.scheme == "https"
        and parsed.hostname in SIGNED_DOWNLOAD_HOSTS
        and (
            ("X-Amz-Signature" in query and "X-Amz-Credential" in query)
            or ("Signature" in query and "AWSAccessKeyId" in query)
        )
    )
USER_AGENT = "GAIAGENESIS-ResearchDataIngest/0.1 (+https://github.com/mikerr001/GAIAGENESIS)"


class _AllowlistedRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = urlparse(newurl).hostname
        previous_host = urlparse(req.full_url).hostname
        if host not in ALLOWED_HOSTS and not (
            previous_host in ALLOWED_HOSTS and _is_signed_s3_url(newurl)
        ):
            raise ModelInputError(f"Dataset redirect host is not allow-listed: {host}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read_dataset_catalog(path: str | Path) -> dict:
    try:
        catalog = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ModelInputError(f"Unable to read research dataset catalog: {exc}") from exc
    if not isinstance(catalog, dict) or catalog.get("schema_version") != "gaiagenesis.research-dataset-catalog/1.0":
        raise ModelInputError("Unsupported research dataset catalog schema.")
    sources = catalog.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ModelInputError("Research dataset catalog must contain a non-empty sources array.")
    seen = set()
    for index, source in enumerate(sources):
        required = {"dataset_id", "title", "doi", "license", "organism", "source_url",
                    "download_url", "file_name", "data_role", "limitations"}
        if not isinstance(source, dict) or set(source) != required:
            raise ModelInputError(f"sources[{index}] must contain exactly {sorted(required)}.")
        dataset_id = source["dataset_id"]
        if not isinstance(dataset_id, str) or not dataset_id.strip() or dataset_id in seen:
            raise ModelInputError(f"sources[{index}].dataset_id must be unique and non-empty.")
        seen.add(dataset_id)
        for field in ("title", "doi", "license", "organism", "source_url", "download_url",
                      "file_name", "data_role"):
            if not isinstance(source[field], str) or not source[field].strip():
                raise ModelInputError(f"sources[{index}].{field} must be non-empty.")
        if not isinstance(source["limitations"], list) or any(not isinstance(x, str) for x in source["limitations"]):
            raise ModelInputError(f"sources[{index}].limitations must be an array of strings.")
        for field in ("source_url", "download_url"):
            parsed = urlparse(source[field])
            allowed_hosts = ALLOWED_HOSTS if field == "download_url" else ALLOWED_SOURCE_HOSTS
            if parsed.scheme != "https" or parsed.hostname not in allowed_hosts:
                raise ModelInputError(f"sources[{index}].{field} must use an allow-listed HTTPS host.")
        if Path(source["file_name"]).name != source["file_name"] or source["file_name"] in {"", ".", ".."}:
            raise ModelInputError(f"sources[{index}].file_name must be a plain filename.")
    return catalog


def _download_one(source: dict, destination: Path, timeout: float, max_bytes: int) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.parent.is_symlink() or destination.is_symlink():
        raise ModelInputError(f"Refusing symlink in research dataset archive path: {destination}")
    if destination.exists():
        digest = hashlib.sha256(destination.read_bytes()).hexdigest()
        return {
            "dataset_id": source["dataset_id"], "file_name": destination.name,
            "status": "ALREADY_PRESENT_NOT_OVERWRITTEN", "bytes": destination.stat().st_size,
            "sha256": digest, "path": str(destination),
        }
    request = Request(source["download_url"], headers={"User-Agent": USER_AGENT, "Accept": "text/csv,*/*"})
    opener = build_opener(_AllowlistedRedirects())
    digest = hashlib.sha256()
    total = 0
    temp_path = None
    try:
        with opener.open(request, timeout=timeout) as response:
            final_host = urlparse(response.geturl()).hostname
            if final_host not in ALLOWED_HOSTS and not _is_signed_s3_url(response.geturl()):
                raise ModelInputError(f"Dataset response host is not allow-listed: {final_host}")
            declared = response.headers.get("Content-Length")
            if declared and int(declared) > max_bytes:
                raise ModelInputError(f"{source['dataset_id']} exceeds the {max_bytes}-byte download limit.")
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=destination.name + ".", suffix=".part",
                dir=destination.parent, delete=False
            ) as handle:
                temp_path = Path(handle.name)
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > max_bytes:
                        raise ModelInputError(f"{source['dataset_id']} exceeds the {max_bytes}-byte download limit.")
                    digest.update(chunk)
                    handle.write(chunk)
        if total == 0:
            raise ModelInputError(f"{source['dataset_id']} returned an empty data file.")
        os.replace(temp_path, destination)
        temp_path = None
    except (OSError, URLError, TimeoutError, ValueError) as exc:
        raise ModelInputError(f"Dataset download failed for {source['dataset_id']}: {exc}") from exc
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass
    return {
        "dataset_id": source["dataset_id"], "file_name": destination.name,
        "status": "DOWNLOADED_RAW_UNMODIFIED", "bytes": total,
        "sha256": digest.hexdigest(), "path": str(destination),
    }


def verify_retrieval_manifest(output_dir: str | Path = "data/raw/research") -> dict:
    """Recompute hashes for every archived raw file without modifying it."""
    root = Path(output_dir)
    if root.exists() and root.is_symlink():
        raise ModelInputError("Research data output directory must not be a symlink.")
    manifest_path = root / "retrieval_manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ModelInputError(f"Unable to read retrieval manifest: {exc}") from exc
    if manifest.get("schema_version") != "gaiagenesis.research-data-retrieval/1.0":
        raise ModelInputError("Unsupported research retrieval manifest schema.")
    checked = []
    for index, record in enumerate(manifest.get("records", [])):
        dataset_id, filename = record.get("dataset_id"), record.get("file_name")
        if not isinstance(dataset_id, str) or Path(dataset_id).name != dataset_id:
            raise ModelInputError(f"Manifest record {index} has an unsafe dataset_id.")
        if not isinstance(filename, str) or Path(filename).name != filename:
            raise ModelInputError(f"Manifest record {index} has an unsafe file_name.")
        dataset_dir = root / dataset_id
        path = dataset_dir / filename
        if dataset_dir.is_symlink() or not path.is_file() or path.is_symlink():
            raise ModelInputError(f"Archived dataset file is missing or unsafe: {path}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        size = path.stat().st_size
        if digest != record.get("sha256") or size != record.get("bytes"):
            raise ModelInputError(f"Checksum or byte-count mismatch for {dataset_id}.")
        checked.append({"dataset_id": dataset_id, "file_name": filename, "bytes": size, "sha256": digest})
    if not checked:
        raise ModelInputError("Retrieval manifest contains no dataset records.")
    return {"status": "ALL_RAW_FILES_VERIFIED", "checked_count": len(checked), "records": checked}


def fetch_research_datasets(
    dataset_ids: list[str],
    *,
    catalog_path: str | Path = "data/research_dataset_catalog.json",
    output_dir: str | Path = "data/raw/research",
    timeout: float = 30.0,
    max_bytes: int = 10 * 1024 * 1024,
) -> dict:
    if not isinstance(dataset_ids, list) or not dataset_ids or any(not isinstance(x, str) or not x for x in dataset_ids):
        raise ModelInputError("Provide one or more non-empty dataset IDs.")
    if len(set(dataset_ids)) != len(dataset_ids):
        raise ModelInputError("Dataset IDs must be unique.")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ModelInputError("timeout must be positive.")
    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes < 1:
        raise ModelInputError("max_bytes must be a positive integer.")
    catalog = read_dataset_catalog(catalog_path)
    records = {record["dataset_id"]: record for record in catalog["sources"]}
    unknown = sorted(set(dataset_ids) - set(records))
    if unknown:
        raise ModelInputError("Unknown dataset IDs: " + ", ".join(unknown))
    root = Path(output_dir)
    if root.exists() and root.is_symlink():
        raise ModelInputError("Research data output directory must not be a symlink.")
    root.mkdir(parents=True, exist_ok=True)
    resolved_root = root.resolve()
    results = []
    for dataset_id in dataset_ids:
        source = records[dataset_id]
        dataset_dir = root / dataset_id
        if dataset_dir.exists() and dataset_dir.is_symlink():
            raise ModelInputError(f"Refusing symlink dataset directory: {dataset_dir}")
        dataset_dir.mkdir(parents=True, exist_ok=True)
        target = dataset_dir / source["file_name"]
        if target.parent.resolve() != (resolved_root / dataset_id):
            raise ModelInputError("Resolved research dataset path escapes its dataset directory.")
        results.append(_download_one(source, target, float(timeout), max_bytes))
    provenance = {
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_data_policy": "PRESERVE_SOURCE_BYTES_NO_PREPROCESSING",
        "records": [
            {
                **result,
                "title": records[result["dataset_id"]]["title"],
                "doi": records[result["dataset_id"]]["doi"],
                "license": records[result["dataset_id"]]["license"],
                "organism": records[result["dataset_id"]]["organism"],
                "source_url": records[result["dataset_id"]]["source_url"],
                "download_url": records[result["dataset_id"]]["download_url"],
                "data_role": records[result["dataset_id"]]["data_role"],
                "limitations": records[result["dataset_id"]]["limitations"],
            }
            for result in results
        ],
        "interpretation": "Retrieval provenance only; no quality-control, calibration or validation claim.",
    }
    root.mkdir(parents=True, exist_ok=True)
    provenance_path = root / "retrieval_manifest.json"
    temp = provenance_path.with_suffix(".json.part")
    temp.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temp, provenance_path)
    return {"retrieval": provenance, "manifest_path": str(provenance_path)}
