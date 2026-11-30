from generation.llm import generate_answer

prompt = "Explain information security in two simple sentences."

answer = generate_answer(prompt)

print("\nGPT Answer:")
print(answer)