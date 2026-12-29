from __future__ import annotations

import io
import tarfile
from pathlib import Path

import pytest

from scripts.research.acquire_pnnl_pb_dp5 import (
    ALLOWED_HOSTS,
    SOURCE_URL,
    _inventory_tar,
    acquire,
)


class FakeResponse:
    def __init__(self, payload: bytes, url: str = SOURCE_URL):
        self.payload = io.BytesIO(payload)
        self.url = url

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def geturl(self):
        return self.url

    def read(self, size=-1):
        return self.payload.read(size)


class FakeOpener:
    def __init__(self, response):
        self.response = response

    def open(self, request, timeout=90):
        return self.response


def _tar_bytes(name="measurements.csv", data=b"time_h,sucrose\n0,1.2\n"):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as archive:
        info = tarfile.TarInfo(name)
        info.size = len(data)
        archive.addfile(info, io.BytesIO(data))
    return stream.getvalue()


def test_inventory_lists_members_without_extracting(tmp_path):
    path = tmp_path / "source.tar"
    payload = b"fixed-bytes"
    path.write_bytes(_tar_bytes(data=payload))
    assert _inventory_tar(path) == [{
        "path": "measurements.csv",
        "size_bytes": len(payload),
        "type": "file",
    }]

def test_inventory_rejects_path_traversal(tmp_path):
    path = tmp_path / "unsafe.tar"
    path.write_bytes(_tar_bytes("../escape.csv"))
    with pytest.raises(ValueError, match="Unsafe archive member"):
        _inventory_tar(path)


def test_acquire_preserves_archive_and_writes_hash_receipt(tmp_path):
    import hashlib
    import json

    payload = _tar_bytes()
    out = tmp_path / "PNNL-PB-DP5"
    result = acquire(out, opener=FakeOpener(FakeResponse(payload)))
    archive = out / "pnnl_pb_dp5_source.tar"
    assert archive.read_bytes() == payload
    assert result["archive_sha256"] == hashlib.sha256(payload).hexdigest()
    assert result["status"] == "RETRIEVED_RAW_ARCHIVE_INVENTORIED_NOT_YET_QC"
    assert json.loads((out / "retrieval_manifest.json").read_text())["archive_bytes"] == len(payload)


def test_acquire_rejects_unapproved_final_host_and_cleans_partial(tmp_path):
    with pytest.raises(ValueError, match="Unapproved final URL"):
        acquire(
            tmp_path / "PNNL-PB-DP5",
            opener=FakeOpener(FakeResponse(_tar_bytes(), "https://evil.example/file.tar")),
        )
    assert not list((tmp_path / "PNNL-PB-DP5").glob("*.tar"))


def test_acquire_refuses_overwrite(tmp_path):
    out = tmp_path / "PNNL-PB-DP5"
    out.mkdir()
    (out / "pnnl_pb_dp5_source.tar").write_bytes(b"preserve")
    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        acquire(out, opener=FakeOpener(FakeResponse(_tar_bytes())))
