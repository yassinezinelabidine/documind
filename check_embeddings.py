"""Check cross-language retrieval on a tiny example before using any PDFs."""
from embeddings_demo import cosine

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TEXTS = [
    "How can I learn Python programming?",
    "Comment apprendre à programmer en Python ?",
    "كيف أتعلم البرمجة بلغة بايثون؟",
    "A snake crawls through the forest.",
]


def check(vectors):
    query, french, arabic, unrelated = vectors
    scores = [cosine(query, other) for other in (french, arabic, unrelated)]
    print("Vector dimensions:", len(query))
    for label, score in zip(("French", "Arabic", "Unrelated"), scores):
        print(f"{label}: {score:.3f}")
    if not min(scores[:2]) > scores[2]:
        raise SystemExit("Check failed: one translation ranked below or tied the unrelated sentence.")
    print("PASS: both translations ranked above the unrelated sentence.")


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    print("Loading model. The first run downloads the weights.")
    model = SentenceTransformer(MODEL, device="cpu")
    vectors = model.encode(TEXTS)
    check(vectors)
