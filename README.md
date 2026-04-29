# rdm-notebook-workflow

Example usage of the `rdm-parser` library inside a Jupyter Notebook. Demonstrates parsing both the BZ011 and Greenlight datasets and uploading standardized records to MongoDB (or producing compatible JSON output as a fallback).

## Installation

```bash
pip install .
```

This installs `rdm-parser` from GitHub (https://github.com/stefanrattay1/parsing_library) and all notebook dependencies automatically.

> [!NOTE]
> To develop against a local clone of the library instead, install it first in editable mode, then install this project:
> ```bash
> pip install -e /path/to/parsing_library
> pip install .
> ```

Optionally, start a local MongoDB instance, or rely on the JSON fallback output.

## Running the Notebook

```bash
jupyter notebook notebooks/mongodb_upload.ipynb
```

The notebook will:
1. Import `rdm_parser.parse_file` from the `rdm-parser` library.
2. Parse both provided data files (`BZ011_Rohdaten.dat` and `test_greenlight.csv`).
3. Either upload the standardized records to MongoDB or write a MongoDB-compatible JSON file.
