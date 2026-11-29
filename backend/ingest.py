"""Extract text -> chunk -> embed -> store in Chroma."""
import re
import uuid
from pathlib import Path

import chromadb
from docx import Document
from pypdf import PdfReader

import config

_client = None
_embedder = None


# ---------- storage / embeddings ----------
def get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer  # lazy: slow import

        _embedder = SentenceTransformer(config.EMBED_MODEL)
    return _embedder


def embed(texts: list[str]) -> list[list[float]]:
    return get_embedder().encode(
        texts, normalize_embeddings=True, show_progress_bar=False
    ).tolist()


def get_collection(name: str | None = None):
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    return _client.get_or_create_collection(
        name or config.COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def drop_collection(name: str) -> None:
    get_collection(name)  # make sure the client exists
    _client.delete_collection(name)


# ---------- 1. extract text (with page numbers) ----------
def _group_paragraphs(paragraphs: list[str], limit: int = 3000) -> list[tuple[int, str]]:
    """DOCX/TXT have no real pages, so group paragraphs into numbered sections."""
    sections, current, size = [], [], 0
    for p in paragraphs:
        if current and size + len(p) > limit:
            sections.append("\n".join(current))
            current, size = [], 0
        current.append(p)
        size += len(p)
    if current:
        sections.append("\n".join(current))
    return [(i + 1, s) for i, s in enumerate(sections)]


def extract_pages(path: str | Path) -> list[tuple[int, str]]:
    """Return [(page_number, text), ...]. For DOCX/TXT the 'page' is a section number."""
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        reader = PdfReader(str(path))
        return [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]
    if ext == ".docx":
        doc = Document(str(path))
        return _group_paragraphs([p.text for p in doc.paragraphs if p.text.strip()])
    if ext == ".txt":
        text = path.read_text(encoding="utf-8", errors="ignore")
        return _group_paragraphs([p for p in re.split(r"\n\s*\n", text) if p.strip()])
    raise ValueError(f"Unsupported file type: {ext}")


# ---------- 2. chunk ----------
def chunk_text(text: str, size: int = config.CHUNK_SIZE, overlap: int = config.CHUNK_OVERLAP) -> list[str]:
    if overlap >= size:
        raise ValueError("overlap must be smaller than chunk size")
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):  # try to end on a sentence or word boundary
            window = start + int(size * 0.8)
            cut = text.rfind(". ", window, end)
            if cut != -1:
                end = cut + 1
            else:
                space = text.rfind(" ", window, end)
                if space != -1:
                    end = space
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


# ---------- 3. embed + store ----------
def ingest_file(
    path: str | Path,
    filename: str,
    doc_id: str | None = None,
    chunk_size: int = config.CHUNK_SIZE,
    overlap: int = config.CHUNK_OVERLAP,
    collection_name: str | None = None,
) -> dict:
    doc_id = doc_id or uuid.uuid4().hex
    texts, metas = [], []
    pages = extract_pages(path)
    for page_num, page_text in pages:
        for chunk in chunk_text(page_text, chunk_size, overlap):
            texts.append(chunk)
            metas.append({"doc_id": doc_id, "file": filename, "page": page_num})

    if not texts:
        raise ValueError("No extractable text found (is this a scanned PDF?)")

    col = get_collection(collection_name)
    batch = 64
    for i in range(0, len(texts), batch):
        t, m = texts[i : i + batch], metas[i : i + batch]
        col.add(
            ids=[f"{doc_id}:{i + j}" for j in range(len(t))],
            documents=t,
            embeddings=embed(t),
            metadatas=m,
        )
    return {"doc_id": doc_id, "file": filename, "pages": len(pages), "chunks": len(texts)}


def list_documents(collection_name: str | None = None) -> list[dict]:
    data = get_collection(collection_name).get(include=["metadatas"])
    docs: dict[str, dict] = {}
    for m in data["metadatas"]:
        d = docs.setdefault(m["doc_id"], {"doc_id": m["doc_id"], "file": m["file"], "chunks": 0})
        d["chunks"] += 1
    return sorted(docs.values(), key=lambda d: d["file"].lower())


def delete_document(doc_id: str, collection_name: str | None = None) -> bool:
    col = get_collection(collection_name)
    if not col.get(where={"doc_id": doc_id}, limit=1)["ids"]:
        return False
    col.delete(where={"doc_id": doc_id})
    return True