# Orbit - Banking Knowledge Assistant

Orbit is a Streamlit RAG application for answering relationship-manager
questions using a curated library of fictional banking loan documents.
It combines semantic retrieval with an OpenAI-compatible chat and embedding
service, and presents document and page citations with each grounded answer.

![Orbit architecture](Architecturediagram.png)

## Features

- Conversational Streamlit interface for loan product and process questions
- PDF and DOCX ingestion from the approved reference catalog
- Recursive text chunking with configurable chunk size and overlap
- OpenAI-compatible embeddings stored in a persistent ChromaDB collection
- Metadata filtering, similarity/hybrid retrieval, and source verification
- Inline citations plus a source panel containing document titles and pages
- Loan-type filtering in the sidebar
- Automatic indexing on app startup and rerun
- Change detection so unchanged documents are not re-embedded
- Removal of vector entries for documents deleted from the catalog
- Central configuration through environment variables and a local `.env` file

The documents and customer data included in this repository are synthetic
educational samples, not real bank policies or customer records.

## Knowledge sources

The reference catalog is
[data/raw/csv/loan_document_index.csv](data/raw/csv/loan_document_index.csv).
It includes synthetic PDF overviews and DOCX relationship-manager guides for:

- Home purchase loans
- Vehicle purchase loans
- Personal loans
- Education loans
- Small business loans

The source files are located in `data/raw/pdf/` and `data/raw/docx/`.
Persistent vector data is stored in `data/vectorstore/chromadb/`.

## Requirements

- Windows with PowerShell
- Python 3.14 is the target runtime
- An OpenAI-compatible API with embedding and chat-completion endpoints

The included `venv/` directory is local and should not be committed. Create or
refresh a virtual environment rather than relying on it for a new setup:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If Python 3.14 package support is unavailable in your environment, use a
Python version that satisfies the package releases installed by
`requirements.txt`.

## Configuration

Create a `.env` file in the repository root:

```dotenv
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-5.1

# Optional indexing and retrieval settings
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
CHUNKING_STRATEGY=recursive
SEARCH_K=5
SEARCH_STRATEGY=similarity
RERANK_MODEL=
DATABASE_URL=
```

`OPENAI_API_KEY` can also be supplied through `API_KEY`.
`OPENAI_BASE_URL` can also be supplied through `API_URL`.
`DATABASE_URL` is reserved for database-backed customer data integrations;
the current chat flow uses the local ChromaDB vector store.

At minimum, configure a valid API key before starting the app. The indexing
service and chat service send text to the configured OpenAI-compatible
endpoints and may incur API charges.

## Run locally

After configuration, start Orbit from the repository root:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Using the existing project environment, the same command is:

```powershell
.\venv\python.exe -m streamlit run app.py
```

The app runs at the local URL shown by Streamlit, typically
`http://localhost:8501`.

## Automatic indexing

When the app starts or reruns, it:

1. Reads the loan document catalog.
2. Calculates a fingerprint from the catalog entry, chunk settings,
   embedding model, and source file contents.
3. Indexes new or changed documents.
4. Removes vector entries whose catalog document ID is no longer present.

Existing indexes created before fingerprint tracking are re-indexed once.
Only changed documents are sent to the embedding service after the initial
index build.

## Project structure

```text
app.py                 Streamlit entry point
frontend/              Chat UI, dashboard, and customer-facing components
ingestion/             PDF/DOCX loading and incremental indexing
chunking/              Text splitting implementations
embedding/             OpenAI-compatible embedding clients
retrieval/             Vector, similarity, metadata, and hybrid retrieval
rag/                   Prompt construction and grounded response generation
config/                Environment and model configuration
database/              ChromaDB and data repository helpers
data/raw/              Synthetic PDF, DOCX, and CSV source data
data/vectorstore/      Persistent local ChromaDB index
tests/                 Unit and integration tests
```

## Validate

Run the test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Run Ruff on the Python source and tests:

```powershell
.\.venv\Scripts\python.exe -m ruff check chunking config database embedding frontend ingestion rag retrieval tests utils app.py
```
