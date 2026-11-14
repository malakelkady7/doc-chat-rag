import re
from openai import OpenAI
from search import search, locate_page

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"
TOP_K = 5              # how many chunks are sent to the LLM
SHOW_SOURCES = False   # True = print the retrieved page ranges after every answer

SYSTEM_PROMPT = """You answer questions about university lecture slides.

Rules:
1. Use ONLY the context in the user's message. Never use outside knowledge.
2. If the context does not contain the answer, reply exactly: Not found in the documents.
3. Do not mention page numbers, slides or file names unless the user asks where or on which page something is stated.
4. If the user asks which page something is on, use the [Page N] tags in the context. Give the exact page number and the file name.
5. Keep answers short and clear."""

# "which page", "what slide", "where is this stated", ...
PAGE_WORDS = re.compile(
    r"\b(pages?|slides?)\b|\bwhere\b.*\b(stated|mentioned|said|written|covered)\b", re.I
)
# words that point back to the previous answer: "which page is THIS on?"
REFERS_BACK = re.compile(r"\b(this|that|it|there|above|previous)\b", re.I)
TAG = re.compile(r"\[Page \d+\]\s*")
# filler words removed from a standalone page question, leaving just the topic
FILLER = re.compile(
    r"\b(which|what|on|page|pages|slide|slides|states?|stated|is|the)\b", re.I
)


def asks_for_page(question):
    return bool(PAGE_WORDS.search(question))


def is_page_followup(question):
    """A page question about the previous answer, e.g. 'which page is this stated on?'"""
    return asks_for_page(question) and (
        bool(REFERS_BACK.search(question)) or len(question.split()) <= 3
    )


def format_context(chunks, keep_pages):
    """Build the context text. Page tags and file names are only shown if the user asked for a page."""
    parts = []
    for doc, meta in chunks:
        if keep_pages:
            parts.append(f"### File: {meta['source']}\n{doc}")
        else:
            parts.append(TAG.sub("", doc))
    return "\n\n".join(parts)


def answer(question, history=None, prior_chunks=None):
    """Return (answer_text, chunks_used)."""
    history = history or []

    # "which page is this on?" -> locate the page of the previous answer in code
    if (prior_chunks and history and is_page_followup(question)
            and not history[-1]["content"].lower().startswith("not found")):
        hit = locate_page(history[-1]["content"], prior_chunks)
        if hit:
            return f"Page {hit[0]} of {hit[1]}.", prior_chunks

    # standalone page question: "which page states the flat-rate pricing example?"
    if asks_for_page(question):
        chunks = search(question, k=TOP_K)
        topic = FILLER.sub("", question)
        topic = " ".join(topic.split())
        hit = locate_page(topic or question, chunks)
        if hit:
            return f"Page {hit[0]} of {hit[1]}.", chunks

    chunks = search(question, k=TOP_K)

    context = format_context(chunks, keep_pages=asks_for_page(question))
    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + history[-6:]
        + [{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}]
    )
    resp = client.chat.completions.create(model=MODEL, messages=messages, temperature=0)
    return resp.choices[0].message.content.strip(), chunks


def print_sources(chunks):
    for _, meta in chunks:
        print(f"  {meta['source']} pages {meta['page']}-{meta['page_end']}")


if __name__ == "__main__":
    history, last_chunks = [], None
    print("Ask about your documents. Type 'sources' to see what was retrieved, 'quit' to exit.")

    while True:
        q = input("\nQuestion: ").strip()
        if not q:
            continue
        if q.lower() == "quit":
            break
        if q.lower() == "sources":
            print_sources(last_chunks or [])
            continue

        text, chunks = answer(q, history, last_chunks)
        print("\n" + text)

        # Page lookups are answered directly from code. Keep them out of the history
        # and keep the previous chunks, so "which page?" can be asked again.
        if text.startswith("Page ") and " of " in text and len(text) < 80:
            continue

        found = not text.lower().startswith("not found")
        if SHOW_SOURCES and found:
            print("\nRetrieved from:")
            print_sources(chunks)

        history += [{"role": "user", "content": q}, {"role": "assistant", "content": text}]
        if found:
            last_chunks = chunks   # keep them so "which page is this?" works next
