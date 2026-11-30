from retrieval.search import search_documents
test_queries = [
    "What are confidentiality, integrity and availability?",
    "How does an ISMS preserve information?",
    "How does information security protect information?",
    "What does ISO 27001 say about confidentiality, integrity and availability?"
]


for query in test_queries:

    print("\n" + "=" * 80)
    print("QUERY:", query)
    print("=" * 80)

    results = search_documents(query, top_k=10)

    for result in results:
        print("\nScore:", round(result.score, 4))
        print("Source:", result.payload["source"])
        print("Page:", result.payload["page"])
        print("Text:", result.payload["text"][:300])