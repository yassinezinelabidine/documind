"""Search a local PDF by meaning. Pass one or more quoted questions."""
from argparse import ArgumentParser
from pathlib import Path

from config import EMBEDDING_MODEL
from embed_pdf import embed_pages
from engine import LIMIT, extract


def semantic_search(question, chunks, vectors, model, top_k=3):
    question = question.strip()
    if not question or top_k < 1:
        raise ValueError("Enter a question and a positive result count.")
    if len(model.tokenizer(question, truncation=False)["input_ids"]) > model.max_seq_length:
        raise ValueError("Please shorten the question to fit the model.")
    query_vector = model.encode(question, normalize_embeddings=True)
    # Both sides have unit length, so each dot product equals cosine similarity.
    scores = vectors @ query_vector
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:top_k]
    return [dict(chunks[i], score=float(scores[i]), chunk=i+1) for i in best]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("questions", nargs="+")
    parser.add_argument("--top", type=int, default=3)
    args = parser.parse_args()
    if args.pdf.stat().st_size > LIMIT:
        parser.error("Choose a PDF up to 10 MiB.")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(EMBEDDING_MODEL, device="cpu", local_files_only=True)
    try:
        chunks, vectors = embed_pages(extract(args.pdf.read_bytes(), preserve_lines=True), model)
        for question in args.questions:
            print(question)
            for hit in semantic_search(question, chunks, vectors, model, args.top):
                print(f"Page {hit['page']} | Chunk {hit['chunk']} | Cosine {hit['score']:.3f}")
                print(hit["text"])
    except ValueError as exc:
        parser.error(str(exc))
