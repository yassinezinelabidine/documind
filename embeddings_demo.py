"""Run with Python. These hand-picked coordinates illustrate similarity only."""
from math import hypot
from engine import terms


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    lengths = hypot(*a) * hypot(*b)
    if not lengths:
        raise ValueError("Cosine similarity requires nonzero vectors")
    return dot / lengths


if __name__ == "__main__":
    # Two illustrative axes: programming education and wildlife.
    question = "How can I learn Python?"
    query_vector = [1.0, 0.1]
    examples = [
        ("A beginner coding tutorial.", [0.9, 0.2]),
        ("A python is a large snake.", [0.1, 1.0]),
    ]
    print(question)
    for sentence, vector in examples:
        common = set(terms(question)) & set(terms(sentence))
        print(sentence)
        print("Shared keywords:", sorted(common))
        print("Cosine similarity:", round(cosine(query_vector, vector), 3))
