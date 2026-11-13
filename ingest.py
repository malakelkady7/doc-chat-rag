import pymupdf
from pathlib import Path

def load_pages(folder="data"):
    pages = []
    for pdf_path in Path(folder).glob("*.pdf"):
        doc = pymupdf.open(pdf_path)
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text()
            text = " ".join(text.split())
            if text.strip():
                pages.append({"source": pdf_path.name, "page": page_num, "text": text})
    return pages

def chunk_pages(pages, chunk_words=150, overlap=30, min_words=15):
    chunks = []
    step = chunk_words - overlap

    # group pages by file, so chunks never mix two PDFs
    by_source = {}
    for p in pages:
        by_source.setdefault(p["source"], []).append(p)

    for source, source_pages in by_source.items():
        words = []        # every word of the PDF, with a page tag before each page
        word_pages = []   # for each item in words, which page it belongs to

        for p in source_pages:
            w = [f"[Page {p['page']}]"] + p["text"].split()
            words.extend(w)
            word_pages.extend([p["page"]] * len(w))

        for start in range(0, len(words), step):
            end = start + chunk_words
            piece = words[start:end]
            if len(piece) < min_words:
                break

            first = word_pages[start]
            last = word_pages[min(end, len(words)) - 1]

            # if the chunk starts in the middle of a page, add that page's tag
            if not piece[0].startswith("[Page "):
                piece = [f"[Page {first}]"] + piece

            chunks.append({
                "id": f"{source}-{start}",
                "source": source,
                "page": first,
                "page_end": last,
                "text": " ".join(piece),
            })
            if end >= len(words):
                break
    return chunks

#main block to test the functions
if __name__ == "__main__":
    pages = load_pages()
    print(len(pages), "pages loaded")
    chunks = chunk_pages(pages)
    print(len(pages), "pages ->", len(chunks), "chunks")
    counts = sorted(len(c["text"].split()) for c in chunks)
    print("smallest:", counts[:10])
    print("median:", counts[len(counts) // 2])
    print(chunks[3]["source"], chunks[3]["page"], "to", chunks[3]["page_end"])
    print(chunks[3]["text"][:300])