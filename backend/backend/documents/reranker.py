from sentence_transformers import CrossEncoder

MODEL_NAME = "BAAI/bge-reranker-base"

print("Loading reranker model...")
reranker = CrossEncoder(MODEL_NAME)
print("Loaded rerenaker model successfully..!")

def rerank_results(question, results, top_k=3):
    if results.empty:
        return results

    pairs = []

    for _, row in results.iterrows():
        chunk_text = str(row["chunk_text"])
        pairs.append((question, chunk_text))

    scores = reranker.predict(pairs)

    results = results.copy()
    results["rerank_score"] = scores

    results = results.sort_values(
        by="rerank_score",
        ascending=False
    )

    return results.head(top_k)