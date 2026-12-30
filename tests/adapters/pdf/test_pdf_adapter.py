import os
import shutil
import time
from pathlib import Path

import pytest

from legacy2mcp.adapters.pdf.adapter import PdfAdapter
from legacy2mcp.adapters.pdf.settings import PdfAdapterSettings

FIX = Path(__file__).parents[2] / "fixtures" / "pdf"


def make(tmp_path, **kw):
    shutil.copy(FIX / "text.pdf", tmp_path / "text.pdf")
    return PdfAdapter(PdfAdapterSettings(root=str(tmp_path), **kw))


def test_list_read_search(tmp_path):
    a = make(tmp_path)
    assert "text.pdf" in str(a.list_documents())
    assert "Hello" in str(a.read_pages("text.pdf", 1, 1))
    r = a.search("hello")
    assert r[0]["page"] == 1 and "Hello" in r[0]["snippet"]


def test_out_of_range(tmp_path):
    with pytest.raises(Exception):
        make(tmp_path).read_pages("text.pdf", 9, 9)


@pytest.mark.parametrize("doc", ["../text.pdf", "/etc/passwd"])
def test_escape(tmp_path, doc):
    with pytest.raises(Exception):
        make(tmp_path).read_pages(doc, 1, 1)


def test_symlink_escape(tmp_path):
    outside = tmp_path.parent / "outside.pdf"
    shutil.copy(FIX / "text.pdf", outside)
    os.symlink(outside, tmp_path / "link.pdf")
    with pytest.raises(Exception):
        make(tmp_path).read_pages("link.pdf", 1, 1)


def test_corrupt_and_size(tmp_path):
    (tmp_path / "bad.pdf").write_bytes(b"nope")
    with pytest.raises(Exception):
        PdfAdapter(PdfAdapterSettings(root=str(tmp_path))).read_pages("bad.pdf", 1, 1)
    with pytest.raises(Exception):
        make(tmp_path, max_file_bytes=10).read_pages("text.pdf", 1, 1)


def test_caps_cut(tmp_path):
    assert (
        "cut" in str(make(tmp_path, max_pages_per_call=1).read_pages("text.pdf", 1, 5)).lower()
       
    )
    assert "cut" in str(make(tmp_path, max_bytes_per_call=1).read_pages("text.pdf", 1, 1)).lower()
    assert "cut" in str(make(tmp_path, max_search_results=1).search("hello")).lower()


def test_reread_and_timeout(tmp_path, monkeypatch):
    a = make(tmp_path)
    a.read_pages("text.pdf", 1, 1)
    time.sleep(0.01)
    os.utime(tmp_path / "text.pdf", None)
    a.read_pages("text.pdf", 1, 1)
    monkeypatch.setattr(PdfAdapter, "_parse", lambda self, p: time.sleep(1))
    with pytest.raises(Exception):
        PdfAdapter(PdfAdapterSettings(root=str(tmp_path), timeout_seconds=0.01)).read_pages(
            "text.pdf", 1, 1
        )

def test_thread_cap_and_cache_bound(tmp_path):
    a = make(tmp_path)
    assert a._slots._value == 2
    assert a._cache_bytes == 0
