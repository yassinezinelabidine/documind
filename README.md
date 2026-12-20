# DocuMind

DocuMind is a local multilingual PDF assistant. It extracts text, stores passage embeddings in PostgreSQL through PGlite and pgvector, retrieves relevant passages, and asks Qwen 2.5 through Ollama to answer with source quotes. The interface is built with React and TypeScript and served by FastAPI.

## What it can do

- Save multiple text PDFs and search one document or the full library in English, French, or Arabic.
- Ask questions through a local language model and see page numbers and exact source quotes.
- Preview a cited page after selecting the original PDF from your computer.
- Use keyword search on the classic page.

A PDF is saved only when you choose **Save to library**. The database stores the filename, extracted text, and vectors under `.documind-db/`. It does not store the original PDF. The folder is excluded from Git. Keep it private and remove it to clear your local library.

## Requirements

- Windows, Python 3.12, Node.js with npm
- Ollama with `qwen2.5:3b` for generated answers
- Internet access for the initial package and model downloads

## Setup

Run these commands in PowerShell from the repository folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm ci
npm run build
.\setup_embeddings.cmd
.\setup_database.cmd
.\setup_ollama.cmd
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:8765/. Ollama should be running for **Ask AI**. **Search** and the library work without it. `Start.cmd` installs packages, builds the frontend, and starts FastAPI after the initial model and database setup.

## How it works

```text
PDF → PyPDF → page-linked passages → multilingual MiniLM embeddings
    → PGlite / pgvector
Question → embedding → cosine similarity search → top 3 passages
    → Qwen 2.5 through Ollama → quote validation → answer and citations
```

The embedding model is `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Its vectors have 384 dimensions. The language model is `qwen2.5:3b`. Answers are grounded in retrieved passages. A quote is checked against its passage before display. This check cannot prove that every statement in an answer follows from the quote, so read the cited page when accuracy matters.

PDFs with scanned images need OCR, which is not included. A chat shows previous questions in the tab, while each question is processed independently. The app is intended for local use. There are no user accounts or access controls for hosting it publicly.

## Development

```powershell
.\.venv\Scripts\python.exe -m unittest -v
npm run build
npm test
```

`npm test` checks vector persistence and ranking using a synthetic document. The Python tests cover extraction, validation, the API, and citation checks. The build transpiles TSX with esbuild. A separate TypeScript type-checking step has not been added yet.

The main files are `app.py` for the API, `engine.py` for PDF extraction and keyword search, `semantic_search.py` for retrieval, `rag.py` for answer generation, `database.mjs` and `schema.sql` for storage, and `frontend/main.tsx` for the interface. API documentation is available at `/docs`. The original interface remains at `/classic`.

## Project status

The local flow has been tested with a saved PDF, English and Arabic questions, an unsupported question, and source preview. The project has no hosted demo. For a public deployment, add authentication, persistent server infrastructure, request isolation, and data handling controls.
