# DocuMind

I built DocuMind to make it easier to find answers in a folder of PDFs without sending the documents to a cloud service. You can save PDFs to a local library, search across them, or ask a question and get an answer with a quote and page number you can check yourself.

The app uses FastAPI for the backend and React with TypeScript for the interface. It extracts text with PyPDF, creates multilingual embeddings with MiniLM, stores them in PGlite with pgvector, and uses Qwen 2.5 through Ollama for answers.

## What you can do

- Search one PDF or your whole library in English, French, or Arabic.
- Ask questions and see the passages and pages used for the answer.
- Open the cited page after selecting the original PDF on your computer.
- Use the simpler keyword search at `/classic`.

## Run it locally

You need Windows, Python 3.12, Node.js with npm, and Ollama. From the project folder in PowerShell:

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

Then open http://127.0.0.1:8765/. The setup scripts download the embedding and language models, so the first run needs an internet connection. After that, Ollama needs to be running for **Ask AI**; search still works without it. You can use `Start.cmd` for later runs.

## How a question gets answered

DocuMind groups lines on the same page into passages of up to 100 words. Neighboring passages share up to 20 words so a sentence can cross a boundary. The tokenizer shortens passages as needed to fit MiniLM. When you ask a question, it finds the closest passages and sends the top three to the local language model. Before showing an answer, it checks that each quote is at least 10 characters long and appears in the cited passage.

The embedding model is `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dimensions), and the answer model is `qwen2.5:3b`. The quote check catches mismatched quotes, but it cannot guarantee that the rest of an answer is correct. Check the cited page for anything important.

If you saved PDFs with the old line-by-line index, save the same files again to replace their passages.

The library stores filenames, extracted text, and vectors in `.documind-db/`. It does not keep copies of the original PDFs. The folder is excluded from Git; deleting it clears the local library.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v
npm run build
npm test
```

The Python tests cover extraction, API behavior, and citations. The npm test checks that vectors can be saved, reopened, and ranked.

## Current limits

Scanned PDFs need OCR, which this project does not include yet. Each question is answered on its own, so the question history in the interface is not conversation memory. I built this for local use; it does not have accounts or access controls for a public server. There is no hosted demo yet.
