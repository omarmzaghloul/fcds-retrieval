# FCDS AI Assistant - Retrieval Service

Search the faculty regulations from Python or a notebook. Each result includes
the article text, article number, source PDF page indices, and a similarity score.

## 1. Clone the repository

You need Git and Python 3.10 or newer. Open a terminal and run the following commands.

```bash
git clone https://github.com/omarmzaghloul/fcds-retrieval.git
cd fcds-retrieval
```

If you already have a clone, run `git pull` from the repository root.

## 2. Create a virtual environment and install the project

On Windows with PowerShell, create and activate the virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, use these commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

From the repository root, install the project in editable mode.

```bash
python -m pip install -e .
```

Pip reads `pyproject.toml`, installs the declared dependencies, and makes the
package importable as `retrieval_app`. Editable mode lets imports use your local
source changes.

## Architecture

- `src/retrieval_app/core/` loads settings, creates embeddings with Sentence
  Transformers, and reads and writes the local Qdrant index.
- `src/retrieval_app/ingestion/` reads cached Markdown or transcribes the configured
  PDF pages with Gemini. It splits the Markdown into articles, embeds them, and
  indexes them in Qdrant.
- `src/retrieval_app/retrieval/` embeds a query and returns the closest articles.
  `service.py` provides `RetrievalService`, and `schemas.py` defines its result type.

## 3. Configure the project and build the index

Copy `.env.example` to `.env` from the repository root.

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bash
# macOS or Linux
cp .env.example .env
```

The defaults use the bundled `data/fcds.pdf` and store the index in
`database/qdrant`. Set `GEMINI_API_KEY` in `.env` to transcribe the PDF. If cached
Markdown already exists at `MARKDOWN_PATH`, ingestion uses it and the key can be
left empty. `START_PAGE` and `END_PAGE` select the PDF pages to transcribe.

Run ingestion from the repository root so relative paths in `.env` resolve correctly.

```bash
python -m retrieval_app.ingestion.cli
```

The embedding model downloads on first use if it is missing from the local cache.
Rerunning ingestion replaces the configured Qdrant collection. Rebuild it if you
change the Markdown or embedding model.

## 4. Query from a notebook

Register the virtual environment as a notebook kernel, then select
**Python (fcds-retrieval)** in your notebook editor.

```bash
python -m pip install ipykernel
python -m ipykernel install --user --name fcds-retrieval --display-name "Python (fcds-retrieval)"
```

Run the following cell after building the index. It works from the repository root
or `notebooks/`. For a notebook elsewhere, set `project_dir` to the absolute path
of your clone.

```python
from pathlib import Path

from retrieval_app.core.config import Settings
from retrieval_app.core.embeddings import EmbeddingModel
from retrieval_app.core.vector_store import VectorStore
from retrieval_app.retrieval.service import RetrievalService

project_dir = Path.cwd()
if project_dir.name == "notebooks":
    project_dir = project_dir.parent

settings = Settings(_env_file=project_dir / ".env")
embeddings = EmbeddingModel(settings.embedding_model)
store = VectorStore(
    project_dir / settings.qdrant_path,
    settings.qdrant_collection,
    embeddings.dimension,
)

try:
    service = RetrievalService(embeddings, store)
    results = service.retrieve("What are the requirements for course registration?", settings.top_k)
finally:
    store.close()

for result in results:
    print(f"Article {result.article_number} | pages {result.page_numbers} | score {result.score:.3f}")
    print(result.text)
```

`page_numbers` uses zero-based PDF page indices. Index `0` is the first page of
the file.
