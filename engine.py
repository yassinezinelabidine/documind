import io

import math
import re
import unicodedata

from collections import Counter



from pypdf import PdfReader

LIMIT = 10 * 1024 * 1024
STOP = set("a an and are at by do does for from how in is it of on or that the this to was were what when where which who with de des du le la les en un une et au aux est que quel quelle quelles quels sont pour dans sur comment ما هو هي من في على".split())


def terms(text):
    plain = ''.join(c for c in unicodedata.normalize('NFD', text.lower())
                    if not unicodedata.combining(c))
    return [w for w in re.findall(r'\w+', plain) if w not in STOP]


def extract(data, *, preserve_lines=False):
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted or len(reader.pages) > 80:
            raise ValueError
        pages = [(p.extract_text() or '').strip() for p in reader.pages]
        if not preserve_lines:
            pages = [' '.join(page.split()) for page in pages]
    except Exception as exc:
        raise ValueError('Use an unlocked PDF with at most 80 pages.') from exc
    if not any(pages):
        raise ValueError('No readable text. Scanned pages need OCR first.')
    return pages


def search(pages, question):
    query = set(terms(question))
    chunks = []
    for number, page in enumerate(pages, 1):
        words = page.split()
        for i in range(0, len(words), 80):
            passage = ' '.join(words[i:i+100])
            chunks.append((number, passage, Counter(terms(passage))))
            if i + 100 >= len(words):
                break
    weights = {w: math.log(1 + len(chunks)/(1 + sum(w in c for _, _, c in chunks)))
               for w in query}
    ranked = []
    for number, passage, counts in chunks:
        score = sum(weights[w] * (1 + math.log(counts[w])) for w in query & counts.keys())
        if score:
            ranked.append((score, number, passage))
    return [{'page': n, 'text': t} for _, n, t in sorted(ranked, reverse=True)[:3]]
