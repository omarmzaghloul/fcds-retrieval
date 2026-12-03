# FCDS AI Assistant Retrieval Service

The FCDS AI Assistant helps students find information in the faculty's academic regulations. This repository provides the retrieval component. It indexes the regulations in local Qdrant and returns matching articles, source PDF page indices (starting at 0), and similarity scores through `POST /retrieve`.

## Run locally

You'll need Git and Python 3.10 or newer. Run these commands from the repository root after cloning.

### 1. Clone the repository

```sh
git clone https://github.com/omarmzaghloul/fcds-retrieval.git
cd fcds-retrieval
```

### 2. Set up Python and copy the configuration

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
Copy-Item .env.example .env
```

**macOS or Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
cp .env.example .env
```

### 3. Build the search index

```sh
python -m retrieval_app.ingestion.cli
```

The bundled `data/fcds.md` works with the default configuration. A Gemini API key is only needed to transcribe the PDF if the Markdown file is missing. The embedding model downloads on first use if it isn't cached.

### 4. Start and try the API

```sh
python -m uvicorn retrieval_app.main:app
```

Open [the API docs](http://127.0.0.1:8000/docs), expand `POST /retrieve`, and select **Try it out**. Use this request body and select **Execute**.

### Optional SQLite course catalog

To initialize or seed the course database, run:

```sh
python -m retrieval_app.sql_ingestion.cli --db-path database/courses.sqlite3
```
