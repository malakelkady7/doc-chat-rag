import numpy as np
import re
from sentence_transformers import SentenceTransformer, CrossEncoder
from ingest import load_pages, chunk_pages

MODEL_NAME = "BAAI/bge-small-en-v1.5"
PREFIX = "Represent this sentence for searching relevant passages: "
SOURCE = "Lecture 3.pdf"      # must match the file name exactly
FETCH = 15                    # candidates pulled before removing overlaps
MAX_K = 5                     # we measure recall@1, @3 and @5

# (chunk_words, overlap) settings to compare
CONFIGS = [(100, 20), (150, 30), (200, 40), (300, 50)]

# (question, [correct pages]); a hit = any correct page inside a retrieved chunk's page range

# Set 1: questions written close to the slide wording (easier)
ORIGINAL = [
    ("What is a business model?", [3]),
    ("What is a value proposition?", [4, 39]),
    ("Why must you build a business model?", [5]),
    ("What does switching costs mean as a business model mechanic?", [6]),
    ("Why is it costly to be the pioneer in a new market?", [7]),
    ("What is the formula for average total cost?", [8]),
    ("How do you calculate ARR from MRR?", [9]),
    ("What are the four dimensions for classifying software business models?", [11]),
    ("What percentage of free users typically convert to paying in the freemium model?", [14]),
    ("How do you tell an eCommerce business from a marketplace?", [17]),
    ("What is the difference between a pipeline business and a platform business?", [18]),
    ("What commission range do marketplaces charge per transaction?", [19]),
    ("What is the chicken-and-egg problem in marketplaces?", [20, 35]),
    ("What are the pros and cons of SaaS?", [24]),
    ("What is flat-rate pricing and what example is given?", [26]),
    ("What is tiered usage pricing?", [28]),
    ("What is outcome-based pricing and why is it emerging?", [30]),
    ("What is the open core model and which companies are examples?", [31]),
    ("What are the three ways to segment customers?", [38]),
    ("What is the Veblen effect?", [53]),
]

# Set 2: same topics, but phrased the way a real student would ask (harder)
PARAPHRASED = [
    ("How do companies earn money from users who pay nothing?", [14, 15]),
    ("Why should a startup test its idea on paper before building anything?", [5, 3]),
    ("Is it smart to be the first company in a brand-new market?", [7]),
    ("Which expenses stay the same no matter how many units I produce?", [8, 47]),
    ("How much money can I expect to receive every year from my subscribers?", [9]),
    ("Why would a customer stay with a vendor even when a cheaper one exists?", [6, 13]),
    ("What is the danger of buyers and sellers going around the platform to deal directly?", [20, 35]),
    ("Which pricing approach charges customers based on how much they actually use?", [27]),
    ("How can a company that gives its source code away still make money?", [31, 51]),
    ("Why do shops price things at $19.99 instead of $20?", [53]),
]

TEST_SETS = {"original": ORIGINAL, "paraphrased": PARAPHRASED}

model = SentenceTransformer(MODEL_NAME)
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
lines = []


def emit(text=""):
    """Print and remember a line, so the results can be saved to a file."""
    print(text)
    lines.append(text)


def shared_pages(a, b):
    """How many pages two chunks have in common (0 if different files)."""
    if a["source"] != b["source"]:
        return 0
    return min(a["page_end"], b["page_end"]) - max(a["page"], b["page"]) + 1


def build_index(pages, chunk_words, overlap):
    chunks = chunk_pages(pages, chunk_words=chunk_words, overlap=overlap)
    clean = [re.sub(r"\[Page \d+\]\s*", "", c["text"]) for c in chunks]   # embed without tags
    embs = model.encode(clean, normalize_embeddings=True, batch_size=32)
    return chunks, embs


def retrieve(question, chunks, embs, pool=10):
    """Vector search for a pool of candidates, remove near-duplicates, then rerank."""
    q = model.encode([PREFIX + question], normalize_embeddings=True)[0]
    scores = embs @ q
    order = np.argsort(-scores)[:FETCH]
    candidates = []
    for i in order:
        c = chunks[i]
        if any(shared_pages(c, p) >= 2 for p in candidates):
            continue
        candidates.append(c)
        if len(candidates) == pool:
            break

    # the reranker reads the question and each chunk together and scores the match
    pairs = [(question, re.sub(r"\[Page \d+\]\s*", "", c["text"])) for c in candidates]
    rerank_scores = reranker.predict(pairs)
    ranked = sorted(zip(rerank_scores, candidates), key=lambda x: -x[0])
    return [c for _, c in ranked[:MAX_K]]


def first_hit_rank(picked, correct_pages):
    """Rank (1-based) of the first chunk that contains a correct page, or None."""
    for rank, c in enumerate(picked, start=1):
        if c["source"] == SOURCE and any(c["page"] <= p <= c["page_end"] for p in correct_pages):
            return rank
    return None


def score(tests, chunks, embs):
    ranks, spans, details = [], [], []
    for question, correct in tests:
        picked = retrieve(question, chunks, embs)
        ranks.append(first_hit_rank(picked, correct))
        top3 = picked[:3]
        spans.append(np.mean([c["page_end"] - c["page"] + 1 for c in top3]))
        details.append([(c["source"], c["page"], c["page_end"]) for c in top3])

    n = len(tests)
    return {
        "chunks": len(chunks),
        "r1": sum(1 for r in ranks if r and r <= 1) / n,
        "r3": sum(1 for r in ranks if r and r <= 3) / n,
        "r5": sum(1 for r in ranks if r and r <= 5) / n,
        "mrr": sum(1 / r for r in ranks if r) / n,
        "span": float(np.mean(spans)),
        "ranks": ranks,
        "details": details,
    }


if __name__ == "__main__":
    pages = load_pages()
    results = {name: {} for name in TEST_SETS}

    for cw, ov in CONFIGS:
        print(f"running chunk_words={cw}, overlap={ov} ...")
        chunks, embs = build_index(pages, cw, ov)
        for name, tests in TEST_SETS.items():
            results[name][(cw, ov)] = score(tests, chunks, embs)

    for name, tests in TEST_SETS.items():
        res = results[name]

        emit(f"\n=== SUMMARY: {name} questions ({len(tests)}) ===")
        emit(f"{'chunk/overlap':<14}{'chunks':>7}{'R@1':>7}{'R@3':>7}{'R@5':>7}{'MRR':>7}{'avg pages in top3':>20}")
        for (cw, ov), r in res.items():
            emit(f"{str(cw) + '/' + str(ov):<14}{r['chunks']:>7}{r['r1']:>7.0%}{r['r3']:>7.0%}"
                 f"{r['r5']:>7.0%}{r['mrr']:>7.2f}{r['span']:>20.1f}")

        emit(f"\n--- rank of first correct chunk, {name} (- = miss) ---")
        emit(f"{'#':<3}{'question':<52}" + "".join(f"{cw:>6}" for cw, _ in CONFIGS))
        for i, (question, correct) in enumerate(tests):
            row = f"{i + 1:<3}{question[:50]:<52}"
            for key in res:
                rank = res[key]["ranks"][i]
                row += f"{(str(rank) if rank else '-'):>6}"
            emit(row)

        emit(f"\n--- misses, {name} (rank worse than 3) ---")
        for (cw, ov), r in res.items():
            for i, rank in enumerate(r["ranks"]):
                if rank is None or rank > 3:
                    q, correct = tests[i]
                    emit(f"[{cw}] Q{i + 1} {q}  (correct page {correct})")
                    for src, a, b in r["details"][i]:
                        emit(f"      {src} pages {a}-{b}")

    with open("eval_results.md", "w", encoding="utf-8") as f:
        f.write("```\n" + "\n".join(lines) + "\n```\n")
    print("\nsaved to eval_results.md")
