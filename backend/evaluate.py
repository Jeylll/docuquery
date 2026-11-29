"""Phase 4: measure retrieval accuracy and compare chunk settings.

1. Put test docs in ../data/
2. Create eval_questions.json:
   [{"question": "What is the leave policy?", "file": "handbook.pdf", "page": 12}, ...]
3. python evaluate.py
"""
import json
from pathlib import Path

from ingest import drop_collection, ingest_file
from retrieve import retrieve

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
QUESTIONS = Path(__file__).resolve().parent / "eval_questions.json"
CONFIGS = [(300, 50), (600, 100), (1000, 150)]  # (chunk_size, overlap)
KS = (3, 5)


def hit(results: list[dict], q: dict, k: int) -> bool:
    return any(r["file"] == q["file"] and r["page"] == q["page"] for r in results[:k])


def main():
    questions = json.loads(QUESTIONS.read_text())
    files = [p for p in DATA_DIR.iterdir() if p.suffix.lower() in {".pdf", ".docx", ".txt"}]
    print(f"{len(questions)} questions, {len(files)} documents\n")
    print(f"{'size':>6} {'overlap':>8} " + " ".join(f"top-{k:<3}" for k in KS))

    for size, overlap in CONFIGS:
        name = f"eval_{size}_{overlap}"
        for f in files:
            ingest_file(f, f.name, doc_id=f.stem, chunk_size=size, overlap=overlap, collection_name=name)
        hits = {k: 0 for k in KS}
        for q in questions:
            results = retrieve(q["question"], k=max(KS), collection_name=name)
            for k in KS:
                hits[k] += hit(results, q, k)
        print(f"{size:>6} {overlap:>8} " + " ".join(f"{hits[k] / len(questions):>6.0%}" for k in KS))
        drop_collection(name)


if __name__ == "__main__":
    main()