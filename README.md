# rdm-notebook-workflow

Example usage of the `rdm-parser` library inside a Jupyter Notebook. Demonstrates parsing both the BZ011 and Greenlight datasets and uploading standardized records to MongoDB (or producing compatible JSON output as a fallback).

**Requirements:** Python 3.10 or later

The library is pure Python (≥3.10) with no external dependencies. For python installation on Linux, you can use:

```bash
sudo apt update && sudo apt install -y python3 python3-pip
```
Windows:

```powershell
# Install latest Python 3.x
winget install Python.Python.3.13

# Or search first to see what's available
winget search Python.Python

```


## Installation

Create and activate a virtual environment, then install the project:

```bash
python3 -m venv .venv           # Windows: python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install .
```

This installs `rdm-parser` from GitHub (https://github.com/stefanrattay1/parsing_library) and all notebook dependencies automatically.

> [!NOTE]
> To develop against a local clone of the library instead, install this project first, then overlay the editable clone (otherwise `pip install .` will reinstall `rdm-parser` from the git URL declared in `pyproject.toml` and clobber the editable install):
> ```bash
> pip install .
> pip install -e /path/to/parsing_library --force-reinstall --no-deps
> ```

## Configuration

Copy the example environment file and edit credentials if needed:

```bash
cp .env.example .env
```

The defaults (`admin` / `admin` on `localhost:27017`) match the Docker Compose setup below.

## MongoDB via Docker

Requires [Docker](https://docs.docker.com/get-docker/) (Docker Desktop on Windows/macOS, or `docker.io` on Linux).

```bash
docker compose up -d --wait    # blocks until the healthcheck passes
docker exec rdm_mongo mongosh -u admin -p admin --eval "db.adminCommand('ping')"
docker compose down            # stop (add -v to wipe the data volume)
```

> [!NOTE]
> On Windows, Docker Desktop must have WSL integration enabled for the active distro
> (Settings → Resources → WSL integration). Mongo will then be reachable at
> `localhost:27017` from both WSL and Windows.

## Running the Notebook

Start MongoDB **before** launching the notebook — otherwise the preflight check will silently fall back to JSON output. Then, with the venv activated:

You can run the notebooks code inside the notebook, or do this:
```bash
jupyter notebook notebooks/mongodb_upload.ipynb
```

> [!TIP]
> Optionally register the venv as a named Jupyter kernel so it shows up in the kernel picker:
> ```bash
> python -m ipykernel install --user --name rdm-workshop --display-name "Python (rdm-workshop)"
> ```

The notebook will:
1. Call `parse_dataset` from the local `rdm_notebook_workflow` helper, which wraps `rdm_parser.parse_file` from the `rdm-parser` library and auto-discovers companion metadata files.
2. Parse both provided data files (`BZ011_Rohdaten.dat` and `test_greenlight.csv`).
3. Either upload the standardized records to MongoDB or write a MongoDB-compatible JSON file.

The sample data files in [`data/`](data/) are committed alongside the notebook so it runs end-to-end without external downloads.

# AI Assistance Disclosure

AI assistance was used for research of docker image options, advice along the way and for agentic coding. Agentic coding (claude code with sonnet4.6 and opus4.7) included: empty structure generation, python methods code generation with input, output and  intended logic as a prompt. The roadmap was written by hand and added to context as a reference for the agent. Some of the notebook's cells (python methods) are optimized using AI.
