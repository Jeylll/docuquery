"""FastAPI app. Run:  uvicorn main:app --reload   then open http://localhost:8000/docs"""
import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import config
from ingest import delete_document, ingest_file, list_documents
from llm import generate_answer
from retrieve import retrieve

app = FastAPI(title="DocuQuery")
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=config.TOP_K, ge=1, le=10)
    doc_ids: list[str] | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/documents", status_code=201)
def upload_document(file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type. Allowed: {sorted(config.ALLOWED_EXTENSIONS)}")

    doc_id = uuid.uuid4().hex
    dest = config.UPLOAD_DIR / f"{doc_id}{ext}"
    limit = config.MAX_UPLOAD_MB * 1024 * 1024
    written = 0
    with dest.open("wb") as out:
        while chunk := file.file.read(1024 * 1024):
            written += len(chunk)
            if written > limit:
                out.close()
                dest.unlink(missing_ok=True)
                raise HTTPException(413, f"File too large (max {config.MAX_UPLOAD_MB} MB)")
            out.write(chunk)

    try:
        return ingest_file(dest, file.filename, doc_id=doc_id)
    except ValueError as e:
        dest.unlink(missing_ok=True)
        raise HTTPException(422, str(e))
    except Exception:
        dest.unlink(missing_ok=True)
        raise


@app.get("/documents")
def get_documents():
    return list_documents()


@app.delete("/documents/{doc_id}")
def remove_document(doc_id: str):
    if not delete_document(doc_id):
        raise HTTPException(404, "Document not found")
    for f in config.UPLOAD_DIR.glob(f"{doc_id}.*"):
        f.unlink(missing_ok=True)   
    return {"deleted": doc_id}


@app.post("/ask")
def ask(req: AskRequest):
    chunks = retrieve(req.question, k=req.top_k, doc_ids=req.doc_ids)
    try:
        answer = generate_answer(req.question, chunks)
    except Exception as e:
        raise HTTPException(502, f"LLM call failed: {type(e).__name__}")

    if answer.startswith(config.NOT_FOUND_MESSAGE):
        return {"answer": config.NOT_FOUND_MESSAGE, "sources": []}

    sources = [
        {
            "doc_id": c["doc_id"],
            "file": c["file"],
            "page": c["page"],
            "snippet": c["text"][:300],
            "score": round(1 - c["distance"], 3),
        }
        for c in chunks
    ]
    return {"answer": answer, "sources": sources}
