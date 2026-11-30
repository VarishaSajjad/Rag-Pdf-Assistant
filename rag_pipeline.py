from retrieval.search import search_documents
from generation.prompt import build_prompt
from generation.llm import generate_answer


def run_rag(question):

    # Step 1: Retrieve relevant chunks from Qdrant
    retrieved_chunks = search_documents(question, top_k=10)
    print("TOTAL RETRIEVED CHUNKS:", len(retrieved_chunks))

    # Step 2: Display retrieved chunks
    print("\n--- Retrieved Chunks ---")

    for i, chunk in enumerate(retrieved_chunks, start=1):
        print(f"\nChunk {i}")
        print("Source:", chunk.payload["source"])
        print("Page:", chunk.payload["page"])
        print("Similarity Score:", round(chunk.score, 4))
        print("Text:", chunk.payload["text"][:300])

    # Step 3: Build prompt using retrieved chunks
    prompt = build_prompt(question, retrieved_chunks)

    # Debug: Inspect the final prompt
    print("\n--- FINAL PROMPT SENT TO LLAMA ---")
    print(prompt)

    # Step 4: Generate answer using Llama
    answer = generate_answer(prompt)

    return answer


if __name__ == "__main__":

    question = input("Ask a question about your PDFs: ")

    answer = run_rag(question)

    print("\n--- RAG Answer ---")
    print(answer)