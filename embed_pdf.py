"""Create page-linked PDF embeddings in memory using the cached model."""
from pathlib import Path
from argparse import ArgumentParser

from config import EMBEDDING_MODEL
from engine import extract, LIMIT


def make_chunks(pages, tokenizer, max_tokens):
    chunks = []
    for page_number, page in enumerate(pages, 1):
        words = page.split()
        start = 0
        while start < len(words):
            end = min(start + 100, len(words))
            while True:
                text = " ".join(words[start:end])
                # Count special tokens too. Never silently truncate a passage.
                size = len(tokenizer(text, truncation=False, verbose=False)["input_ids"])
                if size <= max_tokens:
                    break
                if end == start + 1:
                    raise ValueError(f"One word on page {page_number} exceeds the token limit.")
                end = start + max(1, (end - start) * max_tokens // size)
            chunks.append({"page": page_number, "text": text, "tokens": size})
            if end == len(words):
                break
            start = end - min(20, (end - start) // 2)
    return chunks


def embed_pages(pages, model):
    chunks = make_chunks(pages, model.tokenizer, model.max_seq_length)
    if not chunks:
        raise ValueError("No text to embed.")
    texts = [chunk["text"] for chunk in chunks]
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return chunks, vectors


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    path = parser.parse_args().pdf
    if path.stat().st_size > LIMIT:
        parser.error("Choose a PDF up to 10 MiB.")
    pages = extract(path.read_bytes())
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBEDDING_MODEL, device="cpu", local_files_only=True)
    chunks, vectors = embed_pages(pages, model)
    print("Pages:", len(pages), "Vector matrix:", vectors.shape)
    for i, chunk in enumerate(chunks, 1):
        print(f"Chunk {i}: page {chunk['page']}, {chunk['tokens']} tokens")
