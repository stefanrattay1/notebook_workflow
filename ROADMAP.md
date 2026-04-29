**This roadmap outlines the planned and already implemented features for the notebook workflow.**

# Roadmap for Notebook Workflow Development

## Current Status
- [x] Created folder structure
- [x] `pymongo>=4.0` dependency in `pyproject.toml`
- [x] Basic docker compose (not tested yet)

## MongoDB

- [ ] MongoDB approach --> Docker container --> Add `docker-compose.yml` with `mongo:7` service (port check), test it locally
- [ ] Create MongoDB Time Series collection with `timeField="time_stamp"`, `metaField="metadata"`, `granularity="seconds"`
- [ ] Implement `upload_dataset()`: insert parsed data + metadata into DB
- [ ] Add try/except fallback: if MongoDB is unavailable, write ISO 8601 JSON instead
- [ ] Test the notebook by manually
- [ ] Add automated test for `upload_dataset()` using a local MongoDB instance (e.g. via `mongomock` or a test container)
- [ ] Document connection string and setup steps in `README.md`

## Notebook

- [ ] Install the parsing lib (in `pyproject.toml`)
- [ ] Adapt notebook to import and call both datasets instead of ..
- [ ] Add a cell that runs both data sets (BZ011 + Greenlight) through the parser
- [ ] Add a cell that uploads standardized records to MongoDB (or writes JSON fallback)
- [ ] Add a configuration cell at the top (connection string, file paths, `USE_MONGODB` toggle)
- [ ] Test the notebook by manually, write tests, run end-to-end with jupyter nb convert (or similar)
- [ ] Fallback output: MongoDB-compatible JSON file with standardized records + metadata
- [ ] Documentation inside the notebook

# Ideas & Notes

- spin up a local MongoDB is not for the end user. That is why I will focus documentation on using the DB. Docker compose file is included.

## Future
- GUI instead of notebook
- Sync/upload service (intranet etc)
- pre check of file format (e.g. header, metadata) to route to correct parser