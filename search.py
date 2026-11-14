from store import model, collection
import re
from sentence_transformers import CrossEncoder

PREFIX = "Represent this sentence for searching relevant passages: "
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

PAGE_SPLIT = re.compile(r"\[Page (\d+)\]\s*")


def overlap_pages(a, b):
    if a["source"] != b["source"]:
        return 0
    return min(a["page_end"], b["page_end"]) - max(a["page"], b["page"]) + 1


def search(question, k=5, fetch=15, pool=10):
    q_emb = model.encode([PREFIX + question], normalize_embeddings=True).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=fetch)

    candidates = []
    for doc, meta in zip(res["documents"][0], res["metadatas"][0]):
        if any(overlap_pages(meta, m) >= 2 for _, m in candidates):
            continue
        candidates.append((doc, meta))
        if len(candidates) == pool:
            break

    pairs = [(question, re.sub(r"\[Page \d+\]\s*", "", d)) for d, _ in candidates]
    scores = reranker.predict(pairs)
    ranked = sorted(zip(scores, candidates), key=lambda x: -x[0])
    return [c for _, c in ranked[:k]]


def locate_page(query, chunks):
    """Return (page, source) of the single page that best matches the query.

    Each chunk is split back into per-page segments using the [Page N] tags,
    then the cross-encoder picks the segment closest to the query.
    """
    segs = []
    for doc, meta in chunks:
        parts = PAGE_SPLIT.split(doc)          # ['', '52', 'text', '53', 'text', ...]
        for i in range(1, len(parts), 2):
            text = parts[i + 1].strip()
            if text:
                segs.append((int(parts[i]), meta["source"], text))
    if not segs:
        return None
    scores = reranker.predict([(query, t) for _, _, t in segs])
    page, source, _ = max(zip(segs, scores), key=lambda x: x[1])[0]
    return page, source


if __name__ == "__main__":
    while True:
        q = input("\nQuestion (or 'quit'): ")
        if q == "quit":
            break
        for doc, meta in search(q):
            print(f"\n--- {meta['source']} pages {meta['page']}-{meta['page_end']}")
            print(doc[:300])
