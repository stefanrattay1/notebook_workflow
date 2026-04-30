"""Unit tests for detect_format and parse_dataset."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from rdm_notebook_workflow import detect_format, parse_dataset

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BZ011_FILE = DATA_DIR / "BZ011_Rohdaten.dat"
GREENLIGHT_FILE = DATA_DIR / "test_greenlight.csv"


def test_detect_format_bz011():
    assert detect_format(BZ011_FILE) == "bz011"


def test_detect_format_greenlight():
    assert detect_format(GREENLIGHT_FILE) == "greenlight"


def test_detect_format_unknown(tmp_path: Path):
    f = tmp_path / "weird.txt"
    f.write_text("nothing,that,matches\n1,2,3\n")
    assert detect_format(f) is None


def test_detect_format_skips_blank_lines(tmp_path: Path):
    f = tmp_path / "leading_blanks.csv"
    f.write_text("\n\nFormat,1,,,\n")
    assert detect_format(f) == "greenlight"


def test_parse_dataset_bz011_autodiscovers_metadata():
    pytest.importorskip("rdm_parser")
    result = parse_dataset(BZ011_FILE)

    assert result["errors"] == []
    assert result["records"], "expected non-empty records"
    assert result["metadata"]["testbench"] == "BZ011"


def test_parse_dataset_greenlight_needs_no_metadata():
    pytest.importorskip("rdm_parser")
    result = parse_dataset(GREENLIGHT_FILE)

    assert result["errors"] == []
    assert result["records"], "expected non-empty records"


def test_parse_dataset_missing_metadata_yields_parser_error(tmp_path: Path):
    pytest.importorskip("rdm_parser")
    orphan = tmp_path / "BZ011_orphan.dat"
    # Copy just the header so detection succeeds but no companion metadata exists.
    orphan.write_text(BZ011_FILE.read_text(encoding="latin-1").splitlines()[0] + "\n", encoding="utf-8")

    result = parse_dataset(orphan)

    assert result["records"] == []
    assert result["errors"], "expected an error when BZ011 metadata is missing"


def test_parse_dataset_uses_local_metadata_convention(tmp_path: Path):
    """parse_dataset finds metadata_<stem>.json next to a moved data file."""
    pytest.importorskip("rdm_parser")

    moved_data = tmp_path / "BZ011_Rohdaten.dat"
    moved_meta = tmp_path / "metadata_BZ011_Rohdaten.json"
    moved_data.write_bytes(BZ011_FILE.read_bytes())
    moved_meta.write_text(
        (DATA_DIR / "metadata_BZ011_Rohdaten.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    result = parse_dataset(moved_data)
    assert result["errors"] == []
    assert result["metadata"]["testbench"] == "BZ011"
    # Sanity: metadata file we wrote was actually parseable JSON.
    json.loads(moved_meta.read_text(encoding="utf-8"))
