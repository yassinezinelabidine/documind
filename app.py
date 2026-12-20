from pathlib import Path
from typing import Annotated
import json
import subprocess
from pydantic import BaseModel, Field
from library_cli import database, build_document
from functools import lru_cache
from threading import Lock
from semantic_search import MODEL, embed_lines, semantic_search

from fastapi import Body, Header, FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from engine import LIMIT, extract, search
from models import Passage, SearchRequest

app = FastAPI(title="DocuMind", version="0.3.0")
PUBLIC = Path(__file__).with_name("public")
app.mount("/assets", StaticFiles(directory=PUBLIC), name="assets")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
TECHNOLOGIES = ["FastAPI", "PyPDF", "Python", "React", "TypeScript", "PGlite", "Ollama"]


@app.middleware("http")
async def local_requests(request: Request, call_next):
    if request.method == "POST":
        if request.headers.get("X-DocuMind") != "local":
            return JSONResponse({"error": "Missing X-DocuMind: local header."}, 403)
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or len(size) > 10 or "transfer-encoding" in request.headers:
            return JSONResponse({"error": "Content-Length required."}, 411)
        if int(size) > LIMIT:
            return JSONResponse({"error": "Request exceeds 10 MB."}, 413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(PUBLIC / "index.html")


@app.get("/classic", include_in_schema=False)
def classic():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}


@app.get("/about")
def about():
    return {
        "name": "DocuMind",
        "description": "AI-powered document assistant",
        "version": app.version,
        "technologies": TECHNOLOGIES,
    }


@app.get("/technologies")
def get_technologies(search: str = "", limit: Annotated[int | None, Query(ge=1)] = None):
    """Count all matches before limiting the returned list."""
    matches = [name for name in TECHNOLOGIES if search.lower() in name.lower()]
    return {"technologies": matches[:limit], "total": len(matches)}


@app.get("/technologies/{number}")
def get_technology(number: int):
    if not 1 <= number <= len(TECHNOLOGIES):
        raise HTTPException(status_code=404, detail="Technology not found")
    return {"number": number, "technology": TECHNOLOGIES[number - 1]}


@app.post("/extract")
def extract_pdf(x_documind: Annotated[str, Header(alias="X-DocuMind")] = "local", *, data: Annotated[bytes, Body(media_type="application/pdf")]) -> list[str]:
    """Return one string per PDF page, preserving physical page order."""
    try:
        return extract(data, preserve_lines=True)
    except ValueError as exc:
        raise HTTPException(400, detail=str(exc)) from exc


@app.post("/search")
def find_passages(query: SearchRequest, x_documind: Annotated[str, Header(alias="X-DocuMind")] = "local") -> list[Passage]:
    """Rank up to three excerpts with one-based page numbers."""
    return [Passage(**hit) for hit in search(query.pages, query.question)]


class SemanticPassage(Passage):
    score: float


inference_lock = Lock()


@lru_cache(maxsize=1)
def load_model():
    try:
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer(MODEL, device="cpu", local_files_only=True)
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        raise HTTPException(503, "Run setup_embeddings.cmd or switch to Keywords.") from exc


@lru_cache(maxsize=1)
def index_pages(pages):
    return embed_lines(pages, load_model())


@app.post("/search/semantic")
def find_by_meaning(query: SearchRequest, x_documind: Annotated[str, Header(alias="X-DocuMind")] = "local") -> list[SemanticPassage]:
    """Return the three nearest passages. Scores are cosine similarities."""
    with inference_lock:
        try:
            chunks, vectors = index_pages(tuple(query.pages))
            hits = semantic_search(query.question, chunks, vectors, load_model())
        except ValueError as exc:
            raise HTTPException(422, detail=str(exc)) from exc
    return [SemanticPassage(page=h["page"], text=h.get("context", h["text"]),
                            score=h["score"]) for h in hits]


db_lock = Lock()


def run_db(command, payload=None):
    with db_lock:
        try:
            output = database(command, payload)
            return None if command == "save" else json.loads(output)
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
            raise HTTPException(503, "Library unavailable. Check Node and setup_database.cmd.") from exc


@app.get("/library")
def list_documents():
    return run_db("list")


@app.post("/library")
def save_pdf(name: Annotated[str, Query(min_length=1, max_length=255)],
             data: Annotated[bytes, Body(media_type="application/pdf")],
             x_documind: Annotated[str, Header(alias="X-DocuMind")] = "local"):
    try:
        with inference_lock:
            doc = build_document(Path(name).name, data, load_model())
        run_db("save", doc)
        return {"passages": len(doc["rows"])}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


class LibraryQuery(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    document_id: str | None = Field(default=None, pattern="^[a-f0-9]{64}$")


@app.post("/library/search")
def search_library(query: LibraryQuery,
                   x_documind: Annotated[str, Header(alias="X-DocuMind")] = "local"):
    text = query.question.strip()
    if not text:
        raise HTTPException(422, "Enter a question.")
    with inference_lock:
        model = load_model()
        if len(model.tokenizer(text)["input_ids"]) > model.max_seq_length:
            raise HTTPException(422, "Please shorten your question.")
        vector = model.encode(text, normalize_embeddings=True)
    return run_db("search", {"model": MODEL, "vector": vector.tolist(),
                             "document_id": query.document_id})


@app.post("/library/ask")
def ask_library(query: LibraryQuery,
                x_documind: Annotated[str, Header(alias="X-DocuMind")] = "local"):
    from rag import generate
    hits = search_library(query, x_documind)
    return generate(query.question.strip(), hits)


if __name__ == "__main__":
    import webbrowser
    from threading import Timer
    import uvicorn

    Timer(1, webbrowser.open, args=("http://127.0.0.1:8765/",)).start()
    uvicorn.run(app, host="127.0.0.1", port=8765)
