import shutil
from pathlib import Path

from legacy2mcp.cli import _pdf_config
from legacy2mcp.detect import detect

FIX = Path(__file__).parents[2] / "fixtures" / "pdf" / "text.pdf"


def test_detect_file(tmp_path):
    f = tmp_path / "a b [1].pdf"
    shutil.copy(FIX, f)
    assert detect(str(f)).kind == "pdf"
    cfg, _ = _pdf_config(str(f))
    assert cfg["adapters"][0]["config"]["root"] == str(tmp_path.resolve())
    assert "a b" in cfg["adapters"][0]["config"]["include"][0]


def test_detect_folder(tmp_path):
    shutil.copy(FIX, tmp_path / "x.pdf")
    assert detect(str(tmp_path)).kind == "pdf"
    cfg, _ = _pdf_config(str(tmp_path))
    assert cfg["adapters"][0]["config"]["include"] == ["**/*.pdf"]
