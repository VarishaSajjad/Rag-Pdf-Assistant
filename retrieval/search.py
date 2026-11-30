
from ingestion.embedding_model import model
from database.qdrant import get_qdrant_client

client = get_qdrant_client()


def search_documents(query, top_k=5):
    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    )

    results = client.query_points(
        collection_name="pdf_documents",
        query=query_embedding.tolist(),
        limit=top_k,
        with_payload=True
    ).points

    return results

if __name__ == "__main__":
    query = "What are the requirements for information security?"

    results = search_documents(query, top_k=10)

    for result in results:
        print("\nScore:", result.score)
        print("Source:", result.payload["source"])
        print("Page:", result.payload["page"])
        print("Text:", result.payload["text"])