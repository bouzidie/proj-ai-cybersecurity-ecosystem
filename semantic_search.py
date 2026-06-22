"""
Pure semantic search on MedFlow ChromaDB databases — WITHOUT any LLM call.
Returns the text chunks most semantically similar to the query directly,
with their similarity score. Usable as a CLI script or imported from app.py.
"""
import argparse
import chromadb
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL = "BAAI/bge-base-en-v1.5"
CHROMA_PATH = "./chroma_data"
ALL_COLLECTIONS = ["attack_db", "redteam_db", "actor_db", "detection_db"]

# Below this cosine similarity score, no result is considered genuinely relevant.
# Pro tip: without this threshold, an off-topic query still returns the "least bad"
# available results, giving a false impression of relevance to the user.
RELEVANCE_THRESHOLD = 0.45

_embedder = None
_chroma_client = None


def get_embedder():
    """Load the embedding model once (singleton) instead of reloading on every call."""
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMBEDDING_MODEL)
    return _embedder


def get_chroma_client():
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
    return _chroma_client


def search(query: str, collections: list = None, n_results: int = 5, where: dict = None) -> list:
    """
    Pure semantic search across one or more collections, without LLM.

    Args:
        query: the user's question or keywords.
        collections: databases to query (default: all 4 simultaneously).
        n_results: total number of results to return after merging and sorting.
        where: optional metadata filter, e.g. {"attack_id": "T1566.002"}.

    Returns:
        List of results sorted by descending relevance:
        [{text, score, collection, metadata}, ...]
    """
    collections = collections or ALL_COLLECTIONS
    embedder = get_embedder()
    client = get_chroma_client()

    query_embedding = embedder.encode([query], normalize_embeddings=True).tolist()

    all_results = []
    for name in collections:
        collection = client.get_collection(name)
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where=where,
        )
        docs = results["documents"][0]
        metas = results["metadatas"][0]
        dists = results["distances"][0]

        for doc, meta, dist in zip(docs, metas, dists):
            # With hnsw:space="cosine", Chroma returns a distance between 0 (identical) and 2 (opposite).
            # We convert it to a similarity score, more intuitive for display.
            score = 1 - dist
            all_results.append({
                "text": doc,
                "score": score,
                "collection": name,
                "metadata": meta,
            })

    # Pro tip #1: global merge and sort, even across different databases.
    # This enables searching "across all databases at once" rather than forcing
    # the user to guess which database to search.
    all_results.sort(key=lambda r: r["score"], reverse=True)

    # Pro tip #2: filter by relevance threshold (see RELEVANCE_THRESHOLD above).
    relevant_results = [r for r in all_results if r["score"] >= RELEVANCE_THRESHOLD]

    return relevant_results[:n_results]


def format_results(results: list) -> str:
    """Format results for readable CLI display."""
    if not results:
        return "No sufficiently relevant results found in the knowledge bases."
    lines = []
    for i, r in enumerate(results, 1):
        attack_id = r["metadata"].get("attack_id", "N/A")
        name = r["metadata"].get("name", "")
        snippet = r["text"][:200] + ("..." if len(r["text"]) > 200 else "")
        lines.append(
            f"[{i}] score={r['score']:.3f} | database={r['collection']} | {attack_id} {name}\n    {snippet}"
        )
    return "\n\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pure semantic search (no LLM) on MedFlow databases.")
    parser.add_argument("query", type=str, help="The question or keywords to search.")
    parser.add_argument("--collections", nargs="*", default=None, help="Databases to query (default: all 4).")
    parser.add_argument("--top-k", type=int, default=5, help="Number of results to return.")
    args = parser.parse_args()

    found = search(args.query, collections=args.collections, n_results=args.top_k)
    print(format_results(found))