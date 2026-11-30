
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct



# Connect to local Qdrant
client = QdrantClient(
    url="http://localhost:6333"
)


def get_qdrant_client():
    return client


def create_collection():
    collection_name = "pdf_documents"

    if not client.collection_exists(collection_name):
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )
        print(f"Collection '{collection_name}' created successfully!")
    else:
        print(f"Collection '{collection_name}' already exists!")


def store_embeddings(chunks, embeddings):
    points = []

    for chunk, embedding in zip(chunks, embeddings):
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding.tolist(),
                payload={
                    "text": chunk["text"],
                    "source": chunk["source"],
                    "page": chunk["page"]
                }
            )
        )

    client.upsert(
        collection_name="pdf_documents",
        points=points
    )

    print(f"Stored {len(points)} points in Qdrant.")


def get_all_documents():
    documents = {}
    offset = None

    while True:
        points, offset = client.scroll(
            collection_name="pdf_documents",
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )

        for point in points:
            source = point.payload.get("source", "Unknown")

            if source not in documents:
                documents[source] = {
                    "filename": source,
                    "chunks": 0,
                    "pages": set()
                }

            documents[source]["chunks"] += 1
            documents[source]["pages"].add(
                point.payload.get("page")
            )

        if offset is None:
            break

    return [
        {
            "filename": document["filename"],
            "chunks": document["chunks"],
            "pages": len(document["pages"])
        }
        for document in documents.values()
    ]


from qdrant_client.models import Filter, FieldCondition, MatchValue


def delete_document(filename):

    client.delete(
        collection_name="pdf_documents",
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="source",
                    match=MatchValue(value=filename)
                )
            ]
        ),
        wait=True
    )

    return {
        "message": f"Document '{filename}' deleted successfully."
    }