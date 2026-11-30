
def build_prompt(question, retrieved_chunks):
    context = ""

    for idx, chunk in enumerate(retrieved_chunks, start=1):
        context += f"""
[Source {idx}]
Page: {chunk.payload['page']}
Content: {chunk.payload['text']}
"""

    prompt = f"""
You are a helpful assistant that answers questions using provided PDF documents.

INSTRUCTIONS:
1. Read all the provided sources carefully.
2. Find information that directly or indirectly answers the question.
3. Use relevant statements from the sources to construct your answer.
4. Do not reject information just because the exact wording of the question
   is different from the wording in the document.
5. Do not invent facts that are not supported by the sources.
6. If the answer is available, answer clearly and explain it.
7. If the answer is genuinely unavailable, say:
   "I could not find this information in the provided documents."

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""
    return prompt
