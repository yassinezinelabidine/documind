"""Exercise the actual local index in an isolated folder. Use --ask to include Ollama."""
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app

SAMPLE = Path(__file__).parent / "examples" / "Atlas.pdf"
QUESTIONS = [
    "À quelle heure et dans quelle salle commence l’atelier de robotique ?",
    "What time does the robotics workshop start?",
    "في أي قاعة تقام ورشة الروبوتات؟",
]


def checked(response):
    response.raise_for_status()
    return response.json()


def verify(ask):
    with TemporaryDirectory() as folder, patch.dict(os.environ, {"DOCUMIND_DB_DIR": folder}), \
            TestClient(app, base_url="http://127.0.0.1", headers={"X-DocuMind": "local"}) as client:
        if checked(client.get("/library")):
            raise RuntimeError("Expected an empty test library")
        for _ in range(2):
            checked(client.post("/library", params={"name": SAMPLE.name}, content=SAMPLE.read_bytes(),
                                headers={"Content-Type": "application/pdf"}))
        doc, = checked(client.get("/library"))
        if doc["passages"] != 3:
            raise RuntimeError("Expected one passage per sample page")
        for language, question in zip(["FR", "EN", "AR"], QUESTIONS, strict=True):
            query = {"document_id": doc["id"], "question": question}
            hits = checked(client.post("/library/search", json=query))
            if not hits or hits[0]["page"] != 2 or "14 h 30 dans la salle Jasmin" not in hits[0]["content"]:
                raise RuntimeError(f"{language}: expected the complete page 2 passage first")
            print(f"{language}: page 2 ranked first")
        if ask:
            result = checked(client.post("/library/ask", json={"question": QUESTIONS[0]}))
            print(result)
            if not result["answer"] or not any(s["page"] == 2 for s in result["sources"]):
                raise RuntimeError("No answer with a verified page 2 citation")
            print("Check the answer manually against 14 h 30 and Jasmin.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ask", action="store_true")
    verify(parser.parse_args().ask)
