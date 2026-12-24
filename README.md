# FCDS AI Assistant Retrieval Service

This service provides two APIs for the Faculty of Computer and Data Science:

- `POST /retrieve` searches the faculty regulations indexed in a local Qdrant database.
- `POST /courses/prerequisites` looks up a course and its prerequisites in SQLite. Qwen identifies the course; prerequisite records come directly from the database.
- `POST /courses/prerequisites/nollm` looks up a course by its exact code in SQLite without calling an LLM.

The service runs locally. It does not include model weights in the repository: Ollama downloads the configured Qwen model, and Sentence Transformers downloads the configured embedding model on first use.

## Requirements

- Git
- Python 3.10 or newer
- [Ollama](https://ollama.com/download), running locally
- Enough disk space and network access for the Qwen and embedding models

After installing Ollama, download the configured course model:

```sh
ollama pull qwen2.5:3b
```

Keep Ollama running while using the course prerequisite endpoint. On systems where Ollama is not started automatically, start it in a separate terminal with `ollama serve`.

## Install

Clone the repository and enter its directory:

```sh
git clone https://github.com/omarmzaghloul/fcds-retrieval.git
cd fcds-retrieval
```

Create a virtual environment, install the project, and copy the example configuration.

**Windows (PowerShell):**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
Copy-Item .env.example .env
```

**macOS or Linux:**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
cp .env.example .env
```

The checked-in `database/courses.sqlite3` is ready to use for course prerequisites. To rebuild or seed it from the SQL files, run this after creating `.env`:

```sh
python -m retrieval_app.sql_ingestion.cli
```

## Build the regulation search index

Build the local Qdrant index before starting the API:

```sh
python -m retrieval_app.ingestion.cli
```

The repository includes `data/fcds.md`, so a Gemini API key is not needed for the default setup. A Gemini key is only needed if the Markdown source is missing and must be transcribed from the PDF. The embedding model specified by `EMBEDDING_MODEL` is downloaded on first use; indexing may take several minutes.

## Run the API

From the repository root, start the development server:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m uvicorn retrieval_app.main:app --reload
```

**macOS or Linux** (with the virtual environment activated):

```sh
python -m uvicorn retrieval_app.main:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) to try the endpoints.

### Course prerequisites

`POST /courses/prerequisites`

```json
{
  "query": "What are the prerequisites for Computer Vision?"
}
```

The response contains the matched course and the records stored in SQLite:

```json
{
  "status": "answered",
  "course": {
    "course_code": "02-24-03305",
    "course_name": "Computer Vision"
  },
  "prerequisites": [
    {
      "course_code": "02-24-00109",
      "course_name": "Introduction to Artificial Intelligence"
    }
  ]
}
```

If no prerequisites are recorded, `prerequisites` is an empty array.

For a direct database lookup that does not use Qwen, send the exact course code:

`POST /courses/prerequisites/nollm`

```json
{
  "course_code": "02-24-01405"
}
```

This returns the course and its prerequisites in one database query. For example, `02-24-01405` is Social Data Analytics, with four prerequisites. A known course with no prerequisites returns an empty list; an unknown code returns HTTP 404. Other useful test codes include `02-24-03305` (one prerequisite) and `02-00-00001` (no prerequisites).

### Regulations search

`POST /retrieve` accepts a question and an optional result count:

```json
{
  "query": "What are the graduation requirements?",
  "top_k": 3
}
```

## Configuration

Copy `.env.example` to `.env` and adjust values as needed. `.env` is ignored by Git; do not commit secrets. Paths in the example use forward slashes and work on Windows, macOS, and Linux.

Important settings:

- `OLLAMA_HOST` and `OLLAMA_MODEL`: local Ollama server and course model.
- `EMBEDDING_MODEL`: Sentence Transformers model used for regulation search.
- `QDRANT_PATH` and `QDRANT_COLLECTION`: local vector index location and collection.
- `DATABASE_PATH`: course catalog SQLite file.
- `GEMINI_API_KEY`: only required when the Markdown regulations source must be generated from the PDF.

## Run tests

```sh
python -m unittest discover -s tests -v
```
