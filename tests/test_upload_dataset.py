"""Unit tests for rdm_notebook_workflow.upload_dataset using mongomock."""
from __future__ import annotations

from datetime import datetime

import pytest

mongomock = pytest.importorskip("mongomock")

from rdm_notebook_workflow import upload_dataset  # noqa: E402


def _sample_dataset() -> dict:
    return {
        "metadata": {"testbench": "BZ011", "active_area_cm2": 25},
        "records": [
            {
                "time_stamp": datetime(2024, 8, 5, 13, 11, 2),
                "cell_voltage": 0.00039,
                "current_density": 0.0083936,
            },
            {
                "time_stamp": datetime(2024, 8, 5, 13, 11, 3),
                "cell_voltage": 0.00041,
                "current_density": 0.0084102,
            },
        ],
    }


def test_upload_dataset_inserts_records_and_metadata():
    db = mongomock.MongoClient()["test_db"]

    inserted = upload_dataset(db, _sample_dataset(), "test_col")

    assert inserted == 2
    assert "test_col" in db.list_collection_names()
    docs = list(db["test_col"].find({}))
    assert len(docs) == 2
    for doc in docs:
        assert doc["metadata"] == {"testbench": "BZ011", "active_area_cm2": 25}


def test_upload_dataset_is_idempotent():
    db = mongomock.MongoClient()["test_db"]

    first = upload_dataset(db, _sample_dataset(), "test_col")
    second = upload_dataset(db, _sample_dataset(), "test_col")

    assert first == 2
    assert second == 0
    assert db["test_col"].count_documents({}) == 2
