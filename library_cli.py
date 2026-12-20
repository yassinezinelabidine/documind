"""Explicit local indexing and cross-document search. Run one command at a time."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from engine import LIMIT, extract
from config import EMBEDDING_MODEL
from embed_pdf import embed_pages

ROOT = Path(__file__).resolve().parent


def database(command, data):
    result = subprocess.run(
        ["node", "database.mjs", command], cwd=ROOT,
        input=json.dumps(data, allow_nan=False).encode("utf-8"),
        stdout=subprocess.PIPE, check=True,
    )
    return result.stdout.decode("utf-8")


def document(path, model):
    if path.stat().st_size > LIMIT:
        raise ValueError("Choose a PDF up to 10 MiB.")
    return build_document(path.name, path.read_bytes(), model)


def build_document(name, data, model):
    pages = extract(data, preserve_lines=True)
    chunks, vectors = embed_pages(pages, model)
    rows = [
        {"page": chunk["page"], "text": chunk["text"],
         "vector": vector.tolist()}
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]
    return {"id": hashlib.sha256(data).hexdigest(), "name": name,
            "model": EMBEDDING_MODEL, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["save", "search"])
    parser.add_argument("value", help="PDF path for save, quoted question for search")
    args = parser.parse_args()
    if not (ROOT / "node_modules/@electric-sql/pglite-pgvector").exists():
        parser.error("Run npm ci first.")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBEDDING_MODEL, device="cpu", local_files_only=True)
    if args.action == "save":
        doc = document(Path(args.value), model)
        database("save", doc)
        print(f"Saved {len(doc['rows'])} passages from {doc['name']}.")
    else:
        question = args.value.strip()
        if not question or len(model.tokenizer(question)["input_ids"]) > model.max_seq_length:
            parser.error("Enter a nonempty question within the model token limit.")
        vector = model.encode(question, normalize_embeddings=True)
        hits = json.loads(database("search", {"model": EMBEDDING_MODEL, "vector": vector.tolist()}))
        if not hits:
            print("Save a PDF first.")
        for hit in hits:
            print(f"{hit['name']} | page {hit['page']} | {hit['score']:.3f}")
            print(hit["content"])


if __name__ == "__main__":
    main()
