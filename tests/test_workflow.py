"""Integration tests for the notebook workflow.

These verify that the rdm-parser library produces the standardized
schema the notebook expects, and that the JSON-fallback serializer
round-trips datetimes as ISO 8601 strings.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = PROJECT_ROOT / "notebooks" / "mongodb_upload.ipynb"


def _find_jupyter() -> str | None:
    """Locate the jupyter executable, preferring a project-local venv.

    Checks .venv/ then venv/ (POSIX bin/ and Windows Scripts/) before PATH,
    so tests pick up packages installed into the project's virtualenv even
    when it isn't activated in the shell that runs pytest.
    """
    candidates = []
    for venv in (".venv", "venv"):
        candidates.append(PROJECT_ROOT / venv / "bin" / "jupyter")
        candidates.append(PROJECT_ROOT / venv / "Scripts" / "jupyter.exe")
    for c in candidates:
        if c.exists():
            return str(c)
    return shutil.which("jupyter")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BZ011_FILE = DATA_DIR / "BZ011_Rohdaten.dat"
BZ011_METADATA = DATA_DIR / "metadata_BZ011_Rohdaten.json"
GREENLIGHT_FILE = DATA_DIR / "test_greenlight.csv"

REQUIRED_RECORD_FIELDS = {"time_stamp", "cell_voltage", "current_density"}


def _assert_standardized(dataset: dict) -> None:
    assert set(dataset.keys()) >= {"metadata", "records"}
    assert isinstance(dataset["metadata"], dict)
    assert isinstance(dataset["records"], list) and dataset["records"]

    first = dataset["records"][0]
    assert set(first.keys()) == REQUIRED_RECORD_FIELDS, (
        f"records must contain only {REQUIRED_RECORD_FIELDS}, got {set(first.keys())}"
    )
    assert isinstance(first["time_stamp"], datetime)
    assert isinstance(first["cell_voltage"], (int, float))
    assert isinstance(first["current_density"], (int, float))


def test_bz011_parses_to_standardized_schema():
    parse_file = pytest.importorskip("rdm_parser").parse_file
    dataset = parse_file(BZ011_FILE, BZ011_METADATA)
    _assert_standardized(dataset)
    assert dataset["metadata"].get("testbench") == "BZ011"


def test_greenlight_parses_to_standardized_schema():
    parse_file = pytest.importorskip("rdm_parser").parse_file
    dataset = parse_file(GREENLIGHT_FILE)
    _assert_standardized(dataset)


def test_json_fallback_serializes_datetime_as_iso8601(tmp_path: Path):
    """Mirror the notebook's `to_json_output` contract: datetimes -> ISO 8601 strings."""
    dataset = {
        "metadata": {"testbench": "BZ011", "active_area_cm2": 25},
        "records": [
            {
                "time_stamp": datetime(2024, 8, 5, 13, 11, 2),
                "cell_voltage": 0.00039,
                "current_density": 0.0083936,
            }
        ],
    }

    def default(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f"Not serializable: {type(obj)}")

    out_path = tmp_path / "out.json"
    out_path.write_text(json.dumps(dataset, default=default))

    loaded = json.loads(out_path.read_text())
    assert loaded["records"][0]["time_stamp"] == "2024-08-05T13:11:02"
    assert loaded["metadata"]["active_area_cm2"] == 25


def test_jupyter_is_installed():
    """nbconvert-based end-to-end test depends on a working Jupyter install."""
    jupyter = _find_jupyter()
    assert jupyter is not None, (
        "jupyter not found in .venv/, venv/, or PATH — "
        "install with `pip install -e .[dev]` inside the project venv"
    )
    result = subprocess.run(
        [jupyter, "nbconvert", "--version"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, f"`jupyter nbconvert --version` failed: {result.stderr}"


@pytest.mark.slow
def test_notebook_executes_end_to_end(tmp_path: Path):
    """Run the notebook headlessly via nbconvert and assert it completes without errors."""
    jupyter = _find_jupyter()
    if jupyter is None:
        pytest.skip("jupyter not installed")
    if not NOTEBOOK.exists():
        pytest.skip(f"notebook not found at {NOTEBOOK}")

    out_path = tmp_path / "executed.ipynb"
    result = subprocess.run(
        [
            jupyter, "nbconvert",
            "--to", "notebook",
            "--execute",
            "--output", str(out_path),
            str(NOTEBOOK),
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, (
        f"notebook execution failed:\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
    assert out_path.exists(), "expected executed notebook output was not written"
