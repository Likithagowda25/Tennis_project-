from hybrid_retrieve import hybrid_retrieve
from ollama import chat
from reranker import rerank_results

MODEL_NAME = "mistral"
# MODEL_NAME = "gemma3:1b"
TOP_K = 5

def build_context(results):
    context_parts = []

    for _, row in results.iterrows():
        source = str(row["display_title"]).strip()
        chunk_id = str(row["chunk_id"]).strip()
        topic = str(row["main_topic"]).strip()
        chunk = str(row["chunk_text"]).strip()

        context_parts.append(
            f"Source: {source}\n"
            f"Chunk ID: {chunk_id}\n"
            f"Topic: {topic}\n"
            f"Content:\n{chunk}"
        )

    return "\n\n---\n\n".join(context_parts)

def generate_answer(question):
    results = hybrid_retrieve(question, top_k=TOP_K)
    print("RETRIEVED DATA:", results)

    results = rerank_results(
    question,
    results,
    top_k=3
    )

    if results.empty:
        return "No relevant information found."

    context = build_context(results)

    prompt = f"""
You are a tennis performance analytics assistant.

Answer the question using ONLY the context below.

Rules:
- Do not use outside knowledge.
- Do not infer or add information that is not clearly supported by the context.
- Do not say "implied from context".
- Only include points that are directly supported by the retrieved context.
- Avoid weakly related points even if they appear in retrieved context.
- Prioritise the most directly relevant evidence.
- Do not define terms using general knowledge unless the definition is explicitly present in the retrieved context.
- If the context only describes how a term is used, explain it as "In the retrieved documents..."
- If the question asks for general historical, biographical, ranking, equipment, or current-event information that is not directly answered by the retrieved context, respond only:
  "Not enough information in the provided documents."
- Do not add related background details.
- Limit the answer to 5 bullet points maximum.
- For out-of-scope questions, respond in 1–2 bullets only.
- Do not quote long raw context text in the answer or sources.
- Use source names exactly as provided after "Source:".
- Do not invent or expand source titles.
- When listing sources, include the source title and chunk ID.

If the answer is not present, say:
"Not enough information in the documents."

Question:
{question}

Context:
{context}

Output format:
Answer:
- concise bullet points

Sources:
- Source title — Chunk ID
"""

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]

def main():
    question = input("Enter your question: ").strip()

    if not question:
        print("No question entered.")
        return

    answer = generate_answer(question)

    print("\n=== OLLAMA LLM ANSWER ===")
    print(answer)

if __name__ == "__main__":
    main()