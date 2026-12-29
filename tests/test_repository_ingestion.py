from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.research.repository_ingestion import (
    fetch_figshare_files,
    fetch_zenodo_files,
    inspect_figshare_article,
    inspect_zenodo_record,
)


class _Response:
    def __init__(self, payload, url):
        self._stream = io.BytesIO(payload)
        self.headers = {"Content-Length": str(len(payload))}
        self.url = url

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def geturl(self):
        return self.url

    def read(self, size=-1):
        return self._stream.read(size)


def test_inspect_zenodo_record_normalizes_files_and_license():
    payload = {
        "id": 17041810,
        "doi": "10.5281/zenodo.17041810",
        "metadata": {
            "title": "Lettuce data",
            "license": {"id": "cc-by-4.0"},
            "creators": [{"name": "Example Author"}],
        },
        "files": [{
            "key": "Biomass.xlsx", "size": 1200, "checksum": "md5:abc",
            "links": {"download": "https://zenodo.org/records/17041810/files/Biomass.xlsx"},
        }],
    }
    with patch("gaiagenesis.research.repository_ingestion.build_opener") as factory:
        factory.return_value.open.return_value = _Response(
            json.dumps(payload).encode(),
            "https://zenodo.org/api/records/17041810",
        )
        result = inspect_zenodo_record("17041810")
    assert result["doi"] == "10.5281/zenodo.17041810"
    assert result["license"] == "cc-by-4.0"
    assert result["files"][0]["file_name"] == "Biomass.xlsx"


def test_inspect_figshare_article_normalizes_file_inventory():
    payload = {
        "id": 28801286,
        "title": "Bibb lettuce NPK",
        "doi": "10.15482/USDA/ADC/28801286.v1",
        "license": {"name": "CC0 1.0"},
        "authors": [{"full_name": "Example Author"}],
        "url_public_html": "https://agdatacommons.nal.usda.gov/articles/dataset/28801286",
        "files": [{
            "id": 44, "name": "NPK.CrossT.All.xlsx", "size": 1200,
            "supplied_md5": "abc", "download_url": "https://ndownloader.figshare.com/files/44",
        }],
    }
    with patch("gaiagenesis.research.repository_ingestion.build_opener") as factory:
        factory.return_value.open.return_value = _Response(
            json.dumps(payload).encode(),
            "https://api.figshare.com/v2/articles/28801286",
        )
        result = inspect_figshare_article("28801286")
    assert result["license"] == "CC0 1.0"
    assert result["files"][0]["file_name"] == "NPK.CrossT.All.xlsx"


def test_zenodo_file_download_checks_md5_and_records_sha256(tmp_path):
    payload = b"sample,biomass\nA,12.5\n"
    md5 = hashlib.md5(payload).hexdigest()
    api = {
        "id": 17041810, "doi": "10.5281/zenodo.17041810",
        "metadata": {"title": "Lettuce data", "license": {"id": "cc-by-4.0"}},
        "files": [{
            "key": "Biomass.xlsx", "size": len(payload), "checksum": f"md5:{md5}",
            "links": {"download": "https://zenodo.org/records/17041810/files/Biomass.xlsx"},
        }],
    }
    def fake_open(request, timeout):
        url = request.full_url
        if "/api/records/" in url:
            return _Response(json.dumps(api).encode(), url)
        return _Response(payload, url)
    with patch("gaiagenesis.research.repository_ingestion.build_opener") as factory:
        factory.return_value.open.side_effect = fake_open
        result = fetch_zenodo_files("17041810", ["Biomass.xlsx"], output_dir=tmp_path / "raw")
    saved = tmp_path / "raw" / "ZENODO-17041810" / "Biomass.xlsx"
    assert saved.read_bytes() == payload
    assert result["records"][0]["sha256"] == hashlib.sha256(payload).hexdigest()
    assert result["records"][0]["provider_md5"] == md5


def test_figshare_rejects_unknown_filename_before_download(tmp_path):
    api = {
        "id": 28801286, "title": "Bibb lettuce", "doi": "10.15482/USDA/ADC/28801286.v1",
        "license": {"name": "CC0 1.0"}, "files": [],
    }
    with patch("gaiagenesis.research.repository_ingestion.build_opener") as factory:
        factory.return_value.open.return_value = _Response(
            json.dumps(api).encode(), "https://api.figshare.com/v2/articles/28801286"
        )
        with pytest.raises(ModelInputError, match="absent from repository record"):
            fetch_figshare_files("28801286", ["not-a-real-file.xlsx"], output_dir=tmp_path / "raw")
