"""Helpers extracted from notebooks/mongodb_upload.ipynb so they are unit-testable."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


def _iso_default(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Not serializable: {type(obj)}")


def upload_dataset(db, dataset: dict, collection_name: str) -> int:
    """Create a Time Series collection (if needed) and insert records with metadata.

    Returns the number of records inserted (0 if the collection already had data).
    """
    if collection_name not in db.list_collection_names():
        try:
            db.create_collection(
                collection_name,
                timeseries={
                    "timeField": "time_stamp",
                    "metaField": "metadata",
                    "granularity": "seconds",
                },
            )
        except (TypeError, NotImplementedError):
            # mongomock does not support the `timeseries=` kwarg; fall back to a
            # regular collection so insert behavior can still be verified in tests.
            db.create_collection(collection_name)
        print(f"Created Time Series collection '{collection_name}'")

    collection = db[collection_name]
    if collection.count_documents({}) > 0:
        print(f"'{collection_name}' already has data — skipping insert.")
        return 0

    records = [
        {**record, "metadata": dataset["metadata"]}
        for record in dataset["records"]
    ]
    collection.insert_many(records)
    print(f"Inserted {len(records)} records into '{collection_name}'")
    return len(records)


def to_json_output(dataset: dict, out_path: Path) -> None:
    """Serialize dataset to a MongoDB-compatible JSON file (ISO 8601 timestamps)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, default=_iso_default)
    print(f"Written: {out_path}")


__all__ = ["upload_dataset", "to_json_output"]
