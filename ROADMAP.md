**This roadmap outlines the planned and already implemented features for the notebook workflow.**

# Roadmap for Notebook Workflow Development

## Current Status
- [x] Created folder structure
- [x] `pymongo>=4.0` dependency in `pyproject.toml`
- [x] Basic docker compose (not tested yet)
- [x] MongoDB approach --> Docker container --> Add `docker-compose.yml` with `mongo:7` service (port check), test it locally
- [x] Create MongoDB Time Series collection with `timeField="time_stamp"`, `metaField="metadata"`, `granularity="seconds"`
- [x] Implement `upload_dataset()`: insert parsed data + metadata into DB
- [x] Add try/except fallback: if MongoDB is unavailable, write ISO 8601 JSON instead
- [x] Add automated test for `upload_dataset()` using a local MongoDB instance (e.g. via `mongomock` or a test container)
- [x] Pre-route files by reading the header. Add `rdm_parser.detect_format(path) -> parser_name`, and let `parse_file` dispatch. Then the notebook stays a one-liner no matter how many formats you add.
- [x] Install the parsing lib (in `pyproject.toml`)
- [x] Document connection string and setup steps in `README.md`
- [x] Adapt notebook to import and call both datasets instead of ..
- [x] Add a cell that runs both data sets (BZ011 + Greenlight) through the parser
- [x] Add a cell that uploads standardized records to MongoDB (or writes JSON fallback)
- [x] Add a configuration cell at the top (connection string, file paths, `USE_MONGODB` toggle)
- [x] Test the notebook by manually, write tests, run end-to-end with jupyter nb convert (or similar)
- [x] Fallback output: MongoDB-compatible JSON file with standardized records + metadata
- [x] Documentation inside the notebook
- [x] Move `notebook_workflow.py` from the repo root into a real package (`rdm_notebook_workflow/`). Matches the egg-info name and avoids the root-level import.
- [x] Pre-route files by reading the header. Maybe adjust in the future for different data formats.

# Ideas & Notes
- security of the DB is not a concern for this project, so no auth or network restrictions. The notebook should just connect to `localhost:27017` by default
- spin up a local MongoDB is not for the end user. That is why I will focus documentation on using the DB. Docker compose file is included.

## Future

### Robustness / DX

- Check the shape of each record before upload. Use a small pydantic model for `{time_stamp, cell_voltage, current_density}`. This way a broken parser is caught early, not deep inside Mongo.
- Make `upload_dataset` smarter. Right now it just skips if the collection already has data. Add an `if_exists="replace" | "append" | "skip"` option (or a `--replace` flag). --> Add this to options to choose from maybe   +    Add a unique index on (time_stamp + metadata). Then re-runs can use `bulk_write` upserts safely, instead of the all-or-nothing skip.

### Notebook UX

- Add a small matplotlib plot cell at the end. Show voltage vs. time for each dataset. This turns the notebook from "did it upload?" into "does the data look right?".

### Repo hygiene

- Add CI with GitHub Actions. One job runs `pytest -m "not slow"`. A second job spins up a `mongo:7` service and runs the slow nbconvert test.
- Make sure `.env.example` is actually committed. The README points to it, but it may be missing from git.

### Additional

- GUI instead of notebook
- Sync/upload service (intranet etc)
- pre check of file format (e.g. header, metadata) to route to correct parser