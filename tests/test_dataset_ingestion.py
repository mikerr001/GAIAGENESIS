from __future__ import annotations

import io
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.research.dataset_ingestion import (
    fetch_research_datasets,
    read_dataset_catalog,
)


def _catalog(tmp_path):
    source = {
        "dataset_id": "BCODMO-807402",
        "title": "Measured chlorophyll, particulate organic carbon and nitrogen",
        "doi": "10.26008/1912/bco-dmo.807402.1",
        "license": "CC-BY-4.0",
        "organism": "Synechococcus elongatus CCMP1629",
        "source_url": "https://www.bco-dmo.org/dataset/807402",
        "download_url": "https://datadocs.bco-dmo.org/dataset/807402/file/jAABjOgiGqJ9g8/4A_CHN_Chl.csv",
        "file_name": "4A_CHN_Chl.csv",
        "data_role": "cellular_carbon_nitrogen_chlorophyll",
        "limitations": ["CCMP1629 only; not PCC 7942."],
    }
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"schema_version": "gaiagenesis.research-dataset-catalog/1.0", "sources": [source]}), encoding="utf-8")
    return path


class _Response:
    def __init__(self, content, url):
        self._content = content
        self._stream = io.BytesIO(content)
        self.headers = {"Content-Length": str(len(content))}
        self.url = url

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def geturl(self):
        return self.url

    def read(self, size=-1):
        return self._stream.read(size)


def test_catalog_rejects_non_allowlisted_download_host(tmp_path):
    path = _catalog(tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["sources"][0]["download_url"] = "https://evil.example/data.csv"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ModelInputError, match="allow-listed"):
        read_dataset_catalog(path)


def test_download_preserves_bytes_and_records_sha256(tmp_path):
    import hashlib

    catalog = _catalog(tmp_path)
    payload = b"sample_id,value\nA,1.25\nB,2.50\n"
    source_url = "https://datadocs.bco-dmo.org/dataset/807402/file/jAABjOgiGqJ9g8/4A_CHN_Chl.csv"
    with patch("gaiagenesis.research.dataset_ingestion.build_opener") as opener_factory:
        opener = opener_factory.return_value
        opener.open.return_value = _Response(payload, source_url)
        result = fetch_research_datasets(
            ["BCODMO-807402"], catalog_path=catalog, output_dir=tmp_path / "raw"
        )
    saved = tmp_path / "raw" / "BCODMO-807402" / "4A_CHN_Chl.csv"
    assert saved.read_bytes() == payload
    record = result["retrieval"]["records"][0]
    assert record["sha256"] == hashlib.sha256(payload).hexdigest()
    assert record["status"] == "DOWNLOADED_RAW_UNMODIFIED"
    assert (tmp_path / "raw" / "retrieval_manifest.json").exists()


def test_download_does_not_overwrite_existing_raw_file(tmp_path):
    catalog = _catalog(tmp_path)
    target = tmp_path / "raw" / "BCODMO-807402" / "4A_CHN_Chl.csv"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"already archived")
    with patch("gaiagenesis.research.dataset_ingestion.build_opener") as opener_factory:
        result = fetch_research_datasets(
            ["BCODMO-807402"], catalog_path=catalog, output_dir=tmp_path / "raw"
        )
        opener_factory.assert_not_called()
    assert result["retrieval"]["records"][0]["status"] == "ALREADY_PRESENT_NOT_OVERWRITTEN"


def test_unknown_dataset_id_is_rejected(tmp_path):
    catalog = _catalog(tmp_path)
    with pytest.raises(ModelInputError, match="Unknown dataset IDs"):
        fetch_research_datasets(["NOT-APPROVED"], catalog_path=catalog, output_dir=tmp_path / "raw")


def test_download_size_limit_is_enforced_and_partial_file_removed(tmp_path):
    catalog = _catalog(tmp_path)
    payload = b"123456789"
    source_url = "https://datadocs.bco-dmo.org/dataset/807402/file/jAABjOgiGqJ9g8/4A_CHN_Chl.csv"
    with patch("gaiagenesis.research.dataset_ingestion.build_opener") as opener_factory:
        opener_factory.return_value.open.return_value = _Response(payload, source_url)
        with pytest.raises(ModelInputError, match="download limit"):
            fetch_research_datasets(
                ["BCODMO-807402"], catalog_path=catalog, output_dir=tmp_path / "raw", max_bytes=5
            )
    assert not (tmp_path / "raw" / "BCODMO-807402" / "4A_CHN_Chl.csv").exists()



def test_retrieval_manifest_verifies_raw_file_checksum(tmp_path):
    from gaiagenesis.research.dataset_ingestion import verify_retrieval_manifest
    import hashlib

    root = tmp_path / "raw"
    target = root / "BCODMO-807402" / "4A_CHN_Chl.csv"
    target.parent.mkdir(parents=True)
    payload = b"raw,csv\n1,2\n"
    target.write_bytes(payload)
    manifest = {
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "records": [{
            "dataset_id": "BCODMO-807402",
            "file_name": "4A_CHN_Chl.csv",
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
        }],
    }
    (root / "retrieval_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    result = verify_retrieval_manifest(root)
    assert result["status"] == "ALL_RAW_FILES_VERIFIED"
    assert result["checked_count"] == 1


def test_retrieval_manifest_detects_modified_raw_file(tmp_path):
    from gaiagenesis.research.dataset_ingestion import verify_retrieval_manifest

    root = tmp_path / "raw"
    target = root / "BCODMO-807402" / "4A_CHN_Chl.csv"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"modified")
    manifest = {
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "records": [{
            "dataset_id": "BCODMO-807402",
            "file_name": "4A_CHN_Chl.csv",
            "bytes": 8,
            "sha256": "0" * 64,
        }],
    }
    (root / "retrieval_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ModelInputError, match="Checksum or byte-count mismatch"):
        verify_retrieval_manifest(root)



def test_cli_lists_approved_dataset_catalog(tmp_path, capsys):
    from gaiagenesis.cli.main import main

    catalog = _catalog(tmp_path)
    assert main(["datasets", "list", "--catalog", str(catalog)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["sources"][0]["dataset_id"] == "BCODMO-807402"


def test_repository_evidence_registry_validates():
    from gaiagenesis.provenance.registry import read_source_registry

    registry = read_source_registry("data/research_source_registry.json")
    assert len(registry["records"]) == 8
    assert {record["source_id"] for record in registry["records"]} >= {
        "BCODMO-807402", "BCODMO-807026", "BCODMO-807010",
        "BCODMO-806998", "BCODMO-808174", "BCODMO-807327",
        "PSI-AQUAPEN-MANUAL-2023-07",
    }



def test_signed_official_s3_download_redirect_is_accepted_but_unsigned_is_not():
    from gaiagenesis.research.dataset_ingestion import _is_signed_s3_url

    signed = (
        "https://s3.us-east-1.amazonaws.com/bco-dmo-data/file.csv"
        "?X-Amz-Credential=example&X-Amz-Signature=abc123"
    )
    unsigned = "https://s3.us-east-1.amazonaws.com/bco-dmo-data/file.csv"
    figshare_region = (
        "https://s3-eu-west-1.amazonaws.com/figshare-prod/file.csv"
        "?X-Amz-Credential=example&X-Amz-Signature=abc123"
    )
    assert _is_signed_s3_url(signed)
    assert _is_signed_s3_url(figshare_region)
    assert not _is_signed_s3_url(unsigned)



def test_existing_verified_archive_is_idempotent_and_keeps_original_manifest(tmp_path):
    import hashlib

    catalog = _catalog(tmp_path)
    source = json.loads(catalog.read_text(encoding="utf-8"))["sources"][0]
    root = tmp_path / "raw"
    target = root / source["dataset_id"] / source["file_name"]
    target.parent.mkdir(parents=True)
    payload = b"sample_id,value\nA,1.25\n"
    target.write_bytes(payload)
    manifest = {
        "schema_version": "gaiagenesis.research-data-retrieval/1.0",
        "retrieved_at_utc": "2026-12-01T00:00:00+00:00",
        "raw_data_policy": "PRESERVE_SOURCE_BYTES_NO_PREPROCESSING",
        "interpretation": "Retrieval provenance only.",
        "records": [{
            "dataset_id": source["dataset_id"],
            "file_name": source["file_name"],
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "path": str(target),
            "status": "DOWNLOADED_RAW_UNMODIFIED",
            "title": source["title"],
            "doi": source["doi"],
            "license": source["license"],
            "organism": source["organism"],
            "source_url": source["source_url"],
            "download_url": source["download_url"],
            "data_role": source["data_role"],
            "limitations": source["limitations"],
        }],
    }
    manifest_path = root / "retrieval_manifest.json"
    original = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    manifest_path.write_text(original, encoding="utf-8")
    with patch("gaiagenesis.research.dataset_ingestion.build_opener") as opener_factory:
        result = fetch_research_datasets(
            [source["dataset_id"]], catalog_path=catalog, output_dir=root
        )
        opener_factory.assert_not_called()
    assert result["status"] == "EXISTING_RAW_ARCHIVE_REVERIFIED_NO_CHANGES"
    assert manifest_path.read_text(encoding="utf-8") == original
