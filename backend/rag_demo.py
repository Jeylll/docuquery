"""Phase 1: prove RAG works from the terminal.

    python rag_demo.py ../data/handbook.pdf "What is the leave policy?"
"""
import sys
from pathlib import Path

import config
from ingest import extract_pages, ingest_file, delete_document
from llm import generate_answer
from retrieve import retrieve


def main():
    if len(sys.argv) < 3:
        sys.exit('Usage: python rag_demo.py <file> "<question>"')
    path, question = Path(sys.argv[1]), sys.argv[2]

    print(f"First page preview:\n{extract_pages(path)[0][1][:300]}...\n")
    info = ingest_file(path, path.name, doc_id="demo", collection_name="demo")
    print(f"Ingested {info['chunks']} chunks from {info['pages']} pages\n")

    chunks = retrieve(question, k=config.TOP_K, collection_name="demo")
    answer = generate_answer(question, chunks)
    print("ANSWER:\n", answer, "\n")
    print("SOURCES:")
    for c in chunks:
        print(f"  - {c['file']} p.{c['page']} (distance {c['distance']:.3f})")

    delete_document("demo", collection_name="demo")


if __name__ == "__main__":
    main()