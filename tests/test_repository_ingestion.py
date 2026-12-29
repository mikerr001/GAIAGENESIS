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



def test_figshare_download_verifies_provider_md5_and_preserves_source_bytes(tmp_path):
    payload = b"workbook-placeholder"
    md5 = hashlib.md5(payload).hexdigest()
    api = {
        "id": 28801286, "title": "Bibb lettuce NPK",
        "doi": "10.15482/USDA/ADC/28801286.v2",
        "license": {"name": "CC0"}, "files": [{
            "id": 44, "name": "NPK.CrossT.All.xlsx", "size": len(payload),
            "supplied_md5": md5, "download_url": "https://ndownloader.figshare.com/files/44",
        }],
    }

    def fake_open(request, timeout):
        url = request.full_url
        if "/v2/articles/" in url:
            return _Response(json.dumps(api).encode(), url)
        return _Response(payload, url)

    with patch("gaiagenesis.research.repository_ingestion.build_opener") as factory:
        factory.return_value.open.side_effect = fake_open
        result = fetch_figshare_files(
            "28801286", ["NPK.CrossT.All.xlsx"], output_dir=tmp_path / "raw"
        )
    saved = tmp_path / "raw" / "FIGSHARE-28801286" / "NPK.CrossT.All.xlsx"
    assert saved.read_bytes() == payload
    assert result["records"][0]["provider_md5"] == md5
    assert result["records"][0]["status"] == "DOWNLOADED_RAW_UNMODIFIED"


def test_zenodo_archive_member_extraction_preserves_selected_workbooks(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import fetch_zenodo_archive_members

    archive_path = tmp_path / "fixture.zip"
    workbook_a = b"original-workbook-a"
    workbook_b = b"original-workbook-b"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("Lettuce_growth/Biomass.xlsx", workbook_a)
        archive.writestr("Lettuce_growth/Environment_Solution.xlsx", workbook_b)
        archive.writestr("Lettuce_growth/Canopy Cover/image.jpg", b"image-data")
    archive_bytes = archive_path.read_bytes()
    archive_md5 = hashlib.md5(archive_bytes).hexdigest()
    metadata = {
        "provider": "ZENODO", "record_id": "17041810",
        "title": "Lettuce dataset", "doi": "10.5281/zenodo.17041810",
        "license": "cc-by-4.0", "source_url": "https://zenodo.org/records/17041810",
        "files": [{
            "file_name": "Lettuce_growth.zip",
            "size": len(archive_bytes),
            "checksum": f"md5:{archive_md5}",
            "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
        }],
    }

    def fake_download(source, destination, *, timeout, max_bytes):
        destination.write_bytes(archive_bytes)
        return {
            "file_name": destination.name, "bytes": len(archive_bytes),
            "sha256": hashlib.sha256(archive_bytes).hexdigest(),
            "provider_md5": archive_md5, "status": "DOWNLOADED_RAW_UNMODIFIED",
            "path": str(destination),
        }

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", return_value=metadata), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ):
        result = fetch_zenodo_archive_members(
            "17041810", "Lettuce_growth.zip",
            ["*.xlsx"],
            output_dir=tmp_path / "raw",
        )
    root = tmp_path / "raw" / "ZENODO-17041810"
    assert (root / "Biomass.xlsx").read_bytes() == workbook_a
    assert (root / "Environment_Solution.xlsx").read_bytes() == workbook_b
    assert len(result["records"]) == 2
    assert all(record["archive_sha256"] == hashlib.sha256(archive_bytes).hexdigest() for record in result["records"])


def test_zenodo_archive_member_extraction_rejects_path_traversal(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import fetch_zenodo_archive_members

    archive_path = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("../Biomass.xlsx", b"unsafe")
    archive_bytes = archive_path.read_bytes()
    metadata = {
        "provider": "ZENODO", "record_id": "17041810",
        "title": "Lettuce dataset", "doi": "10.5281/zenodo.17041810",
        "license": "cc-by-4.0", "source_url": "https://zenodo.org/records/17041810",
        "files": [{
            "file_name": "Lettuce_growth.zip", "size": len(archive_bytes),
            "checksum": None, "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
        }],
    }

    def fake_download(source, destination, *, timeout, max_bytes):
        destination.write_bytes(archive_bytes)
        return {"bytes": len(archive_bytes), "sha256": hashlib.sha256(archive_bytes).hexdigest(), "provider_md5": None}

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", return_value=metadata), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ):
        with pytest.raises(ModelInputError, match="Unsafe ZIP member path"):
            fetch_zenodo_archive_members(
                "17041810", "Lettuce_growth.zip", ["Biomass.xlsx"], output_dir=tmp_path / "raw"
            )


def test_inspect_zenodo_archive_members_records_inventory_and_hash(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import inspect_zenodo_archive_members

    archive_path = tmp_path / "fixture.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("Lettuce_growth/Biomass_data.xlsx", b"biomass")
        archive.writestr("Lettuce_growth/Environment_Solution.xlsx", b"environment")
    payload = archive_path.read_bytes()
    md5 = hashlib.md5(payload).hexdigest()
    metadata = {
        "provider": "ZENODO", "record_id": "17041810",
        "title": "Lettuce dataset", "doi": "10.5281/zenodo.17041810",
        "license": "cc-by-4.0", "source_url": "https://zenodo.org/records/17041810",
        "files": [{
            "file_name": "Lettuce_growth.zip", "size": len(payload),
            "checksum": f"md5:{md5}",
            "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
        }],
    }

    def fake_download(source, destination, *, timeout, max_bytes):
        destination.write_bytes(payload)
        return {
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "provider_md5": md5,
        }

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", return_value=metadata), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ):
        result = inspect_zenodo_archive_members("17041810", "Lettuce_growth.zip")
    assert result["status"] == "ARCHIVE_INVENTORIED_NOT_EXTRACTED"
    assert result["archive"]["sha256"] == hashlib.sha256(payload).hexdigest()
    assert [item["path"] for item in result["members"]] == [
        "Lettuce_growth/Biomass_data.xlsx",
        "Lettuce_growth/Environment_Solution.xlsx",
    ]


def test_inspect_zenodo_archive_members_rejects_windows_path_traversal(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import inspect_zenodo_archive_members

    archive_path = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr(r"..\\escape.xlsx", b"unsafe")
    payload = archive_path.read_bytes()
    metadata = {
        "provider": "ZENODO", "record_id": "17041810",
        "title": "Lettuce dataset", "doi": "10.5281/zenodo.17041810",
        "license": "cc-by-4.0", "source_url": "https://zenodo.org/records/17041810",
        "files": [{
            "file_name": "Lettuce_growth.zip", "size": len(payload),
            "checksum": None,
            "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
        }],
    }

    def fake_download(source, destination, *, timeout, max_bytes):
        destination.write_bytes(payload)
        return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", return_value=metadata), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ):
        with pytest.raises(ModelInputError, match="Unsafe ZIP member path"):
            inspect_zenodo_archive_members("17041810", "Lettuce_growth.zip")


def test_zenodo_wildcard_selection_requires_explicitly_raised_file_limit(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import fetch_zenodo_archive_members

    archive_path = tmp_path / "fixture.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("Lettuce_growth/a_biomass_measured.png", b"a")
        archive.writestr("Lettuce_growth/b_biomass_measured.png", b"b")
    payload = archive_path.read_bytes()
    md5 = hashlib.md5(payload).hexdigest()
    metadata = {
        "provider": "ZENODO", "record_id": "17041810",
        "title": "Lettuce dataset", "doi": "10.5281/zenodo.17041810",
        "license": "cc-by-4.0", "source_url": "https://zenodo.org/records/17041810",
        "files": [{
            "file_name": "Lettuce_growth.zip", "size": len(payload),
            "checksum": f"md5:{md5}",
            "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
        }],
    }

    def fake_download(source, destination, *, timeout, max_bytes):
        destination.write_bytes(payload)
        return {
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "provider_md5": md5,
        }

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", return_value=metadata), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ):
        with pytest.raises(ModelInputError, match="above the 1-file limit"):
            fetch_zenodo_archive_members(
                "17041810", "Lettuce_growth.zip", ["*_biomass_measured.png"],
                output_dir=tmp_path / "raw", max_selected_files=1,
            )
        result = fetch_zenodo_archive_members(
            "17041810", "Lettuce_growth.zip", ["*_biomass_measured.png"],
            output_dir=tmp_path / "raw2", max_selected_files=2,
        )
    assert len(result["records"]) == 2


def test_zenodo_archive_exact_members_skip_redownload_when_archive_md5_unchanged(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import fetch_zenodo_archive_members

    archive_path = tmp_path / "stable.zip"
    member_bytes = b"stable-source-member"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("folder/Biomass.xlsx", member_bytes)
    archive_bytes = archive_path.read_bytes()
    archive_md5 = hashlib.md5(archive_bytes).hexdigest()
    metadata = {
        "provider": "ZENODO", "record_id": "17041810", "title": "Lettuce dataset",
        "doi": "10.5281/zenodo.17041810", "license": "cc-by-4.0",
        "source_url": "https://zenodo.org/records/17041810",
        "files": [{
            "file_name": "Lettuce_growth.zip", "size": len(archive_bytes),
            "checksum": f"md5:{archive_md5}",
            "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
        }],
    }

    def fake_download(source, destination, *, timeout, max_bytes):
        destination.write_bytes(archive_bytes)
        return {
            "bytes": len(archive_bytes), "sha256": hashlib.sha256(archive_bytes).hexdigest(),
            "provider_md5": archive_md5,
        }

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", return_value=metadata), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ) as download:
        first = fetch_zenodo_archive_members(
            "17041810", "Lettuce_growth.zip", ["Biomass.xlsx"], output_dir=tmp_path / "raw"
        )
        assert first["status"] == "RAW_DATA_RETRIEVED_OR_EXTENDED"
        second = fetch_zenodo_archive_members(
            "17041810", "Lettuce_growth.zip", ["Biomass.xlsx"], output_dir=tmp_path / "raw"
        )
    assert second["status"] == "EXISTING_RAW_ARCHIVE_REVERIFIED_NO_CHANGES"
    assert second["archive_md5"] == archive_md5
    assert download.call_count == 1


def test_zenodo_archive_changed_md5_reextracts_existing_member(tmp_path):
    import zipfile
    from gaiagenesis.research.repository_ingestion import fetch_zenodo_archive_members

    def make_archive(path, member_bytes):
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("folder/Biomass.xlsx", member_bytes)
        payload = path.read_bytes()
        return payload, hashlib.md5(payload).hexdigest()

    archive1, md5_1 = make_archive(tmp_path / "first.zip", b"old-member")
    archive2, md5_2 = make_archive(tmp_path / "second.zip", b"new-member")
    assert md5_1 != md5_2

    active_archive = {"payload": archive1, "md5": md5_1}

    def metadata_for():
        return {
            "provider": "ZENODO", "record_id": "17041810", "title": "Lettuce dataset",
            "doi": "10.5281/zenodo.17041810", "license": "cc-by-4.0",
            "source_url": "https://zenodo.org/records/17041810",
            "files": [{
                "file_name": "Lettuce_growth.zip", "size": len(active_archive["payload"]),
                "checksum": f"md5:{active_archive['md5']}",
                "download_url": "https://zenodo.org/records/17041810/files/Lettuce_growth.zip",
            }],
        }

    def fake_download(source, destination, *, timeout, max_bytes):
        payload = active_archive["payload"]
        destination.write_bytes(payload)
        return {
            "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            "provider_md5": active_archive["md5"],
        }

    with patch("gaiagenesis.research.repository_ingestion.inspect_zenodo_record", side_effect=lambda *a, **k: metadata_for()), patch(
        "gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download
    ):
        fetch_zenodo_archive_members(
            "17041810", "Lettuce_growth.zip", ["Biomass.xlsx"], output_dir=tmp_path / "raw"
        )
        active_archive.update({"payload": archive2, "md5": md5_2})
        second = fetch_zenodo_archive_members(
            "17041810", "Lettuce_growth.zip", ["Biomass.xlsx"], output_dir=tmp_path / "raw"
        )

    saved = tmp_path / "raw" / "ZENODO-17041810" / "Biomass.xlsx"
    assert saved.read_bytes() == b"new-member"
    assert second["records"][0]["archive_md5"] == md5_2
    assert second["records"][0]["sha256"] == hashlib.sha256(b"new-member").hexdigest()


def test_fetch_openei_ufs2_uses_fixed_14_file_allowlist_and_records_provenance(tmp_path):
    from urllib.parse import urlparse
    from gaiagenesis.research.repository_ingestion import fetch_openei_ufs2, OPENEI_UFS2_FILES

    def fake_download(source, destination, *, timeout, max_bytes):
        payload = ("source:" + source["file_name"]).encode("utf-8")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        return {
            "file_name": destination.name,
            "bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "provider_md5": hashlib.md5(payload).hexdigest(),
            "status": "DOWNLOADED_RAW_UNMODIFIED",
            "path": str(destination),
        }

    with patch("gaiagenesis.research.repository_ingestion._download_repository_file", side_effect=fake_download) as download:
        result = fetch_openei_ufs2(output_dir=tmp_path / "raw")

    assert len(OPENEI_UFS2_FILES) == 14
    assert result["status"] == "RAW_DATA_RETRIEVED_OR_EXTENDED"
    assert len(result["records"]) == 14
    assert download.call_count == 14
    assert all(record["dataset_id"] == "OPENEI-689" for record in result["records"])
    assert all(record["license"] == "CC-BY-4.0" for record in result["records"])
    assert all(urlparse(record["download_url"]).hostname == "data.openei.org" for record in result["records"])
    manifest = json.loads((tmp_path / "raw" / "retrieval_manifest.json").read_text(encoding="utf-8"))
    assert len([r for r in manifest["records"] if r["dataset_id"] == "OPENEI-689"]) == 14


def test_fetch_openei_ufs2_enforces_total_download_budget(tmp_path):
    from gaiagenesis.core.errors import ModelInputError
    from gaiagenesis.research.repository_ingestion import fetch_openei_ufs2

    with pytest.raises(ModelInputError, match="batch budget"):
        fetch_openei_ufs2(output_dir=tmp_path / "raw", max_total_bytes=1_000_000)


def test_atp3_ufs2_profile_reconciles_harvest_and_composition_tracking_ids(tmp_path):
    import csv
    from gaiagenesis.research.atp3_ufs2 import profile_ufs2_dataset

    raw = tmp_path / "raw"
    dataset = raw / "OPENEI-689"
    dataset.mkdir(parents=True)
    names = [
        "harvestdata.apr032014.ka32.csv", "summary.combined.apr032014.ka32.csv",
        "instrumentation.apr032014.ka32.csv", "instrumentation.daily.apr032014.ka32.csv",
        "weather.apr032014.ka32.csv", "weather.daily.apr032014.ka32.csv",
        "atp3ufs2composition.csv",
    ]
    headers = {
        names[0]: ["SiteID","ExperimentID","StrainID","SourceID","BatchID","Date","PondID","TreatmentID","Harvest.","Harvest.Vol..L.","AFDW..g.L.","AFDW..g."],
        names[1]: ["SiteID","ExperimentID","PondID","DateTime","StrainID","SourceID","BatchID","TreatmentID","Harvest.","Harvest.Vol..L.","AFDW..g.L.","AFDW..g.","Analytical.Sample.ID","Tracking.ID"],
        names[2]: ["SiteID","ExperimentID","PondID","DateTime","PAR (umol.m2.s)","Cond (mS.cm)","pH","DO (mg.L)","DO (%sat)"],
        names[3]: ["SiteID","ExperimentID","PondID","Date"],
        names[4]: ["SiteID","ExperimentID","DateTime"],
        names[5]: ["SiteID","ExperimentID","Date"],
        names[6]: ["ExperimentID","SiteID","StrainID","SourceID","BatchID","PondID","Analytical.Sample.ID.x","Tracking.ID"],
    }
    rows = {
        names[0]: [["ASU","APR032014","KA32","SRC","BATCH","04-16-2014 06:59","P1","1x, 0.11","1","10","0.5","5"]],
        names[1]: [
            ["ASU","APR032014","P1","4/16/2014 6:59","KA32","SRC","BATCH","1x, 0.11","1","10","0.5","5","ASU_P1_04162014","260"],
            ["ASU","APR032014","P1","4/16/2014 6:59","KA32","SRC","BATCH","1x, 0.11","1","10","0.5","5","ASU_P1_04162014","260"],
        ],
        names[2]: [["ASU","APR032014","P1","4/16/2014 6:59","","50000","8","15","180"]],
        names[3]: [["ASU","APR032014","P1","4/16/2014"]],
        names[4]: [["ASU","APR032014","4/16/2014 6:59"]],
        names[5]: [["ASU","APR032014","4/16/2014"]],
        names[6]: [["APR032104","ASU","KA32","SRC","BATCH","1","ASU_P1_04162014_rep1","260"]],
    }
    manifest_records = []
    for name in names:
        path = dataset / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(headers[name])
            writer.writerows(rows[name])
        payload = path.read_bytes()
        manifest_records.append({"dataset_id":"OPENEI-689","file_name":name,"path":str(path),"bytes":len(payload),"sha256":hashlib.sha256(payload).hexdigest(),"license":"CC-BY-4.0"})
    for index in range(7):
        name = f"definition-{index}.pdf"
        path = dataset / name
        path.write_bytes(b"definition")
        payload = path.read_bytes()
        manifest_records.append({"dataset_id":"OPENEI-689","file_name":name,"path":str(path),"bytes":len(payload),"sha256":hashlib.sha256(payload).hexdigest(),"license":"CC-BY-4.0"})
    (raw / "retrieval_manifest.json").write_text(json.dumps({"records":manifest_records}),encoding="utf-8")

    profile = profile_ufs2_dataset(raw_dir=raw)
    assert profile["harvest_mass_reconciliation"]["status"] == "PASS"
    assert profile["harvest_to_summary_join"]["harvest_file_rows_matched"] == 1
    assert profile["composition_to_summary_join"]["composition_rows_matched"] == 1
    assert profile["composition_to_summary_join"]["experiment_id_discrepancy"] is True
    assert profile["composition_to_summary_join"]["field_mismatch_counts"]["normalized_PondID"] == 0
    assert profile["files"][names[1]]["fully_blank_rows"] == 0
    assert profile["files"][names[1]]["exact_duplicate_row_count"] == 1


def test_atp3_ufs2_profile_rejects_corrupt_manifest_hash(tmp_path):
    from gaiagenesis.research.atp3_ufs2 import profile_ufs2_dataset
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "retrieval_manifest.json").write_text(json.dumps({"records":[]}),encoding="utf-8")
    with pytest.raises(Exception, match="Expected 14 OPENEI-689"):
        profile_ufs2_dataset(raw_dir=raw)
