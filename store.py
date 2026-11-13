import chromadb
from sentence_transformers import SentenceTransformer
from ingest import load_pages, chunk_pages
import re 

#Loads the embedding model
model = SentenceTransformer("BAAI/bge-small-en-v1.5")
#Connects to a Chroma database saved in a folder called chroma_db
client = chromadb.PersistentClient(path="chroma_db")
#A collection is like a table in a normal database. This opens the one named docs, or creates it if it doesn’t exist yet.
collection = client.get_or_create_collection("docs")

if __name__ == "__main__":
    pages = load_pages()
    chunks = chunk_pages(pages)

    try:
        client.delete_collection("docs")
    except Exception:
        pass
    collection = client.get_or_create_collection("docs")

    texts = [c["text"] for c in chunks]
    clean = [re.sub(r"\[Page \d+\]\s*", "", t) for t in texts]
    embeddings = model.encode(clean, normalize_embeddings=True).tolist()

    collection.add(
        ids=[c["id"] for c in chunks],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"source": c["source"], "page": c["page"], "page_end": c["page_end"]} for c in chunks],
    )
    print("stored", collection.count(), "chunks")