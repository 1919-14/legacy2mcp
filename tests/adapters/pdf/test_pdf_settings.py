import pytest
from pydantic import ValidationError

from legacy2mcp.adapters.pdf.settings import PdfAdapterSettings


def test_defaults():
    s = PdfAdapterSettings(root="/tmp/docs")
    assert s.include == ["**/*.pdf"] and s.timeout_seconds > 0


def test_no_write_flag():
    with pytest.raises(ValidationError):
        PdfAdapterSettings(root="/tmp", allow_write_operations=True)


def test_include_escape():
    with pytest.raises(ValidationError):
        PdfAdapterSettings(root="/tmp", include=["../*.pdf"])


def test_limits_positive():
    with pytest.raises(ValidationError):
        PdfAdapterSettings(root="/tmp", timeout_seconds=0)
