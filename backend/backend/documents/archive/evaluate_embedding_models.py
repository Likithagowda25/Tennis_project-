from pathlib import Path
import pandas as pd
import numpy as np
import re
import time
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CHUNKS_FILE = BASE_DIR / "outputs" / "documents" / "document_chunks.xlsx"
OUTPUT_FILE = BASE_DIR / "outputs" / "documents" / "embedding_model_comparison.xlsx"

MODELS = [
    "all-MiniLM-L6-v2"
]

TEST_QUESTIONS = [
    "What factors contribute to lumbar spine injuries?",
    "How do different drills impact player load differently?",
    "How do hard courts and grass courts differ?",
    "How is wearable technology used in tennis?",
    "What is the difference between movement load and stroke load?"
]

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def tokenize(text):
    return clean_text(text).split()

def min_max_normalize(scores):
    scores = np.array(scores, dtype="float32")
    if scores.max() == scores.min():
        return np.zeros_like(scores)
    return (scores - scores.min()) / (scores.max() - scores.min())

def bm25_scores(question, chunk_texts):
    corpus_tokens = [tokenize(text) for text in chunk_texts]
    bm25 = BM25Okapi(corpus_tokens)
    return bm25.get_scores(tokenize(question))

def evaluate_model(model_name, df):
    print(f"\nLoading model: {model_name}")
    model = SentenceTransformer(model_name)

    chunk_texts = df["chunk_text"].fillna("").astype(str).tolist()

    start_time = time.time()
    chunk_embeddings = model.encode(chunk_texts, convert_to_numpy=True, show_progress_bar=True)
    embedding_time = time.time() - start_time

    rows = []

    for question in TEST_QUESTIONS:
        q_start = time.time()

        if "bge" in model_name.lower():
            encoded_question = f"Represent this sentence for searching relevant passages: {question}"
        else:
            encoded_question = question

        question_embedding = model.encode([encoded_question], convert_to_numpy=True)

        semantic_scores = cosine_similarity(question_embedding, chunk_embeddings)[0]
        keyword_scores = bm25_scores(question, chunk_texts)

        semantic_norm = min_max_normalize(semantic_scores)
        keyword_norm = min_max_normalize(keyword_scores)

        final_scores = (0.7 * semantic_norm) + (0.3 * keyword_norm)

        top_indices = np.argsort(final_scores)[::-1][:5]

        retrieval_time = time.time() - q_start

        for rank, idx in enumerate(top_indices, start=1):
            rows.append({
                "model": model_name,
                "question": question,
                "rank": rank,
                "file_name": df.iloc[idx]["original_file_name"],
                "title": df.iloc[idx]["display_title"],
                "topic": df.iloc[idx]["main_topic"],
                "chunk_id": df.iloc[idx]["chunk_id"],
                "semantic_score": float(semantic_norm[idx]),
                "bm25_score": float(keyword_norm[idx]),
                "final_score": float(final_scores[idx]),
                "retrieval_time_seconds": round(retrieval_time, 3),
                "embedding_time_seconds": round(embedding_time, 3),
                "chunk_preview": str(df.iloc[idx]["chunk_text"])[:500]
            })

    return rows

def main():
    df = pd.read_excel(CHUNKS_FILE)

    all_rows = []

    for model_name in MODELS:
        model_rows = evaluate_model(model_name, df)
        all_rows.extend(model_rows)

    result_df = pd.DataFrame(all_rows)
    result_df.to_excel(OUTPUT_FILE, index=False)

    print("\n=== MODEL COMPARISON COMPLETE ===")
    print(f"Saved to: {OUTPUT_FILE}")

    print("\nSummary:")
    print(result_df.groupby("model")[["retrieval_time_seconds", "embedding_time_seconds"]].mean())

if __name__ == "__main__":
    main()