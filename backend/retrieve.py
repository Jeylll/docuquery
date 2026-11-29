"""Find the chunks most relevant to a question."""
import config
from ingest import embed, get_collection


def retrieve(
    question: str,
    k: int = config.TOP_K,
    doc_ids: list[str] | None = None,
    collection_name: str | None = None,
) -> list[dict]:
    col = get_collection(collection_name)
    total = col.count()
    if total == 0:
        return []
    res = col.query(
        query_embeddings=embed([question]),
        n_results=min(k, total),
        where={"doc_id": {"$in": doc_ids}} if doc_ids else None,
        include=["documents", "metadatas", "distances"],
    )
    return [
        {
            "doc_id": meta["doc_id"],
            "file": meta["file"],
            "page": meta["page"],
            "text": doc,
            "distance": dist,
        }
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]