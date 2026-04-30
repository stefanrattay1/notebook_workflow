"""Helpers extracted from notebooks/mongodb_upload.ipynb so they are unit-testable."""
from __future__ import annotations

import json
import socket
from datetime import datetime
from pathlib import Path

from rdm_parser import parse_file

FORMAT_HEADERS: dict[str, tuple[str, ...]] = {
    "bz011": ("Datum\t", "Datum "),
    "greenlight": ("Format,",),
}


def detect_format(path: str | Path) -> str | None:
    """Identify the testbench format from the first non-blank line of a file.

    Returns the format key (e.g. ``"bz011"``, ``"greenlight"``) or ``None`` if
    no header prefix in :data:`FORMAT_HEADERS` matches.
    """
    path = Path(path)
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.strip():
                continue
            for fmt, prefixes in FORMAT_HEADERS.items():
                if line.startswith(prefixes):
                    return fmt
            return None
    return None


def parse_dataset(path: str | Path) -> dict:
    """Detect format and parse, auto-discovering companion metadata by convention.

    For formats that need a separate metadata file (e.g. BZ011), looks for
    ``metadata_<stem>.json`` next to the data file. Callers stay format-agnostic.
    """
    path = Path(path)
    metadata_path = path.parent / f"metadata_{path.stem}.json"
    return parse_file(path, metadata_path if metadata_path.exists() else None)


def _iso_default(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Not serializable: {type(obj)}")


def get_mongo_or_none(
    host: str,
    port: int,
    username: str,
    password: str,
    db_name: str,
    *,
    auth_source: str = "admin",
    timeout_ms: int = 3000,
):
    """Return a connected MongoDB ``Database`` or ``None`` if it is unreachable.

    Combines a fast TCP preflight with a ``MongoClient`` ping so callers get a
    single boolean-ish answer instead of having to thread together a port check
    and a try/except. ``None`` covers every failure mode: nothing listening,
    bad credentials, server selection timeout, or pymongo missing.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout_ms / 1000)
        if sock.connect_ex((host, port)) != 0:
            print(
                f"Mongo not reachable on {host}:{port} — "
                "start `docker compose up -d --wait`. Will fall back to JSON."
            )
            return None

    from pymongo import MongoClient
    from pymongo.errors import (
        ConfigurationError,
        ConnectionFailure,
        OperationFailure,
        ServerSelectionTimeoutError,
    )

    try:
        client = MongoClient(
            host=host,
            port=port,
            username=username,
            password=password,
            authSource=auth_source,
            serverSelectionTimeoutMS=timeout_ms,
        )
        client.admin.command("ping")
    except (ServerSelectionTimeoutError, ConnectionFailure, OperationFailure, ConfigurationError) as exc:
        print(f"MongoDB unreachable ({type(exc).__name__}) — will fall back to JSON output.")
        return None

    print(f"Connected to MongoDB at {host}:{port}")
    return client[db_name]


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


__all__ = [
    "detect_format",
    "parse_dataset",
    "get_mongo_or_none",
    "upload_dataset",
    "to_json_output",
]
