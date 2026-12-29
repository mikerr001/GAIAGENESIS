from __future__ import annotations

"""Retrieve and inventory the immutable PNNL PB-DP5 processed data package.

This script preserves the provider archive byte-for-byte. It does not parse,
normalize, fit, or promote biological measurements into the shared ledger.
"""

import hashlib
import json
import os
import tarfile
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

SOURCE_URL = (
    "https://g-83fdd0.1beed.03c0.data.globus.org/"
    "cartuids/36835_b0297021fd0e07f37460689d1c9f2d3e.tar"
)
ALLOWED_HOSTS = {"g-83fdd0.1beed.03c0.data.globus.org"}
MAX_BYTES = 250 * 1024 * 1024
DATASET_ID = "PNNL-PB-DP5"
DOI = "10.25584/2510499"


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
            raise urllib.error.HTTPError(
                newurl, code, "Redirect target is not allow-listed", headers, fp
            )
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _inventory_tar(path: Path) -> list[dict]:
    inventory = []
    with tarfile.open(path, mode="r:*") as archive:
        for member in archive.getmembers():
            # Reject path traversal and links; inventory only, never extract.
            target = Path(member.name)
            if target.is_absolute() or ".." in target.parts:
                raise ValueError(f"Unsafe archive member path: {member.name!r}")
            if member.issym() or member.islnk() or member.isdev():
                raise ValueError(f"Unsupported archive member type: {member.name!r}")
            inventory.append({
                "path": member.name,
                "size_bytes": member.size,
                "type": "file" if member.isfile() else "directory" if member.isdir() else "other",
            })
    return inventory


def acquire(output_dir: Path, *, opener=None) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = output_dir / "pnnl_pb_dp5_source.tar"
    manifest_path = output_dir / "retrieval_manifest.json"

    if archive_path.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing raw archive: {archive_path}"
        )

    parsed = urlparse(SOURCE_URL)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("PNNL source URL is outside the explicit HTTPS allow-list")

    client = opener or urllib.request.build_opener(SafeRedirectHandler())
    request = urllib.request.Request(
        SOURCE_URL, headers={"User-Agent": "GAIAGENESIS-research-ingestion/0.1"}
    )
    fd, temporary_name = tempfile.mkstemp(prefix=".pnnl-pb-dp5-", dir=output_dir)
    os.close(fd)
    temporary_path = Path(temporary_name)
    try:
        total = 0
        with client.open(request, timeout=90) as response, temporary_path.open("wb") as out:
            final_url = response.geturl()
            final = urlparse(final_url)
            if final.scheme != "https" or final.hostname not in ALLOWED_HOSTS:
                raise ValueError(f"Unapproved final URL: {final_url}")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_BYTES:
                    raise ValueError(f"PNNL archive exceeds {MAX_BYTES} byte safety limit")
                out.write(chunk)
        os.replace(temporary_path, archive_path)
        inventory = _inventory_tar(archive_path)
        receipt = {
            "schema_version": "gaiagenesis.dataset-retrieval-receipt/1.0",
            "dataset_id": DATASET_ID,
            "provider": "PNNL DataHub",
            "accession": "PB-DP5",
            "doi": DOI,
            "organism": "Synechococcus elongatus PCC 7942",
            "license": "CC-BY-4.0",
            "source_url": SOURCE_URL,
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "archive_path": str(archive_path.as_posix()),
            "archive_bytes": archive_path.stat().st_size,
            "archive_sha256": _sha256(archive_path),
            "archive_member_count": len(inventory),
            "archive_members": inventory,
            "status": "RETRIEVED_RAW_ARCHIVE_INVENTORIED_NOT_YET_QC",
            "scientific_scope": (
                "Processed extracellular sucrose measurements only; not direct "
                "net carbon fixation, O2 evolution, CO2 uptake or gas transfer."
            ),
        }
        manifest_path.write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return receipt
    except Exception:
        temporary_path.unlink(missing_ok=True)
        archive_path.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    result = acquire(Path("data/raw/research/PNNL-PB-DP5"))
    print(json.dumps(result, indent=2, sort_keys=True))
