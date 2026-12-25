# DocuMind

I built DocuMind to make it easier to find answers in a folder of PDFs without sending the documents to a cloud service. You can save PDFs to a local library, search across them, or ask a question and get an answer with a quote and page number you can check yourself.

The app uses FastAPI for the backend and React with TypeScript for the interface. It extracts text with PyPDF, creates multilingual embeddings with MiniLM, stores them in PGlite with pgvector, and uses Qwen 2.5 through Ollama for answers.

[Guide en français](docs/Guide.md) · [PDF](docs/Guide-DocuMind.pdf) · [Sample document](examples/Atlas.pdf)

![DocuMind answering a question about the Atlas workshop with a quote from page 2](docs/answer.png)

## What you can do

- Search one PDF or your whole library in English, French, or Arabic.
- Ask questions and see the passages and pages used for the answer.
- Open the cited page after selecting the original PDF on your computer.
- Use the simpler keyword search at `/classic`.

## Run it locally

On Windows, install Python 3.12 and Node.js with npm. Open PowerShell in the repository folder. The first setup downloads the dependencies and the multilingual embedding model, builds the frontend and checks the database.

```powershell
.\Setup.cmd
```

For **Ask AI**, install and open Ollama, then run `.\setup_ollama.cmd` once to download Qwen and test a citation. You can use **Search** without Ollama.

Start the app with `.\Start.cmd` and open http://127.0.0.1:8765/. The API reference is at http://127.0.0.1:8765/docs. Stop the server with Ctrl+C. Run `npm.cmd run build` after frontend changes.

## Try it with a sample

Choose **Add PDF**, open [Atlas.pdf](examples/Atlas.pdf) and click **Save to library**. The sample is a fictional workshop schedule in French. Try “What time does the robotics workshop start?” in **Search**. Page 2 should come first. In **Ask AI**, try “À quelle heure et dans quelle salle commence l’atelier de robotique ?” and check the citation against the original. The time and room are on separate lines (14 h 30, salle Jasmin).

Use unlocked text PDFs up to 10 MiB and 80 pages. Keep your original files for previews.

## How a question gets answered

DocuMind groups lines on the same page into passages of up to 100 words. Neighboring passages share up to 20 words so a sentence can cross a boundary. The tokenizer shortens passages as needed to fit MiniLM. When you ask a question, it finds the closest passages and sends the top three to the local language model. Before showing an answer, it checks that each quote is at least 10 characters long and appears in the cited passage.

The embedding model is `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dimensions), and the answer model is `qwen2.5:3b`. The quote check catches mismatched quotes, but it cannot guarantee that the rest of an answer is correct. Check the cited page for anything important.

If you saved PDFs with the old line-by-line index, select each original through **Add PDF** and click **Re-index PDF**.

The library stores filenames, extracted text, and vectors in `.documind-db/`. It does not keep copies of the original PDFs. The folder is excluded from Git; deleting it clears the local library.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v
npm.cmd run build
npm.cmd test
```

The Python tests cover extraction, API behavior, and citations. The npm test checks that vectors can be saved, reopened, and ranked.

For a real retrieval test, run `.\.venv\Scripts\python.exe -X utf8 verify_demo.py` after setup. It saves the sample twice in a temporary database and checks the first result in French, English and Arabic. Add `--ask` to request a cited answer from Ollama.

## Current limits

Scanned PDFs need OCR, which this project does not include yet. Each question is answered on its own, so the question history in the interface is not conversation memory. I built this for local use; it does not have accounts or access controls for a public server. There is no hosted demo yet.
