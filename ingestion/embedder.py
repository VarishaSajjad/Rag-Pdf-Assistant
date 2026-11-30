from ingestion.embedding_model import model
from ingestion.loader import load_pdfs
from ingestion.chunker import chunk_documents
from database.qdrant import create_collection, store_embeddings



def generate_embeddings(chunks):
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings

if __name__ == "__main__":
    documents = load_pdfs()
    chunks = chunk_documents(documents)

    embeddings = generate_embeddings(chunks)

    print("Total chunks:", len(chunks))
    print("Embedding shape:", embeddings.shape)

    create_collection()
    store_embeddings(chunks, embeddings)