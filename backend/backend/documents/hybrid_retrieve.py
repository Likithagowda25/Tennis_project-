from pathlib import Path
import pandas as pd
import numpy as np
import faiss
import re
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INDEX_FILE = BASE_DIR / "outputs" / "documents" / "faiss_index.bin"
METADATA_FILE = BASE_DIR / "outputs" / "documents" / "faiss_metadata.xlsx"

MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 5
FAISS_WEIGHT = 0.7
BM25_WEIGHT = 0.3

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

def load_data():
    index = faiss.read_index(str(INDEX_FILE))
    metadata_df = pd.read_excel(METADATA_FILE)
    metadata_df["chunk_text"] = metadata_df["chunk_text"].fillna("").astype(str)
    return index, metadata_df

def faiss_search(question, index, metadata_df):
    print("Loading faiss search model..")
    model = SentenceTransformer(MODEL_NAME)
    print("Loaded faiss search model..")


    query_embedding = model.encode([question], convert_to_numpy=True).astype("float32")
    faiss.normalize_L2(query_embedding)

    scores, indices = index.search(query_embedding, len(metadata_df))

    faiss_scores = np.zeros(len(metadata_df), dtype="float32")

    for score, idx in zip(scores[0], indices[0]):
        if idx != -1:
            faiss_scores[idx] = score

    return faiss_scores

def bm25_search(question, metadata_df):
    corpus_tokens = [tokenize(text) for text in metadata_df["chunk_text"]]
    bm25 = BM25Okapi(corpus_tokens)

    query_tokens = tokenize(question)
    bm25_scores = bm25.get_scores(query_tokens)

    return bm25_scores

def hybrid_retrieve(question, top_k=TOP_K):
    index, metadata_df = load_data()

    faiss_scores = faiss_search(question, index, metadata_df)
    bm25_scores = bm25_search(question, metadata_df)

    faiss_norm = min_max_normalize(faiss_scores)
    bm25_norm = min_max_normalize(bm25_scores)

    final_scores = (FAISS_WEIGHT * faiss_norm) + (BM25_WEIGHT * bm25_norm)

    metadata_df["faiss_score"] = faiss_norm
    metadata_df["bm25_score"] = bm25_norm
    metadata_df["final_score"] = final_scores

    results = metadata_df.sort_values(by="final_score", ascending=False).head(top_k)

    return results[[
        "original_file_name",
        "display_title",
        "main_topic",
        "chunk_id",
        "chunk_text",
        "faiss_score",
        "bm25_score",
        "final_score"
    ]]

def main():
    question = input("Enter your question: ").strip()

    if not question:
        print("No question entered.")
        return

    results = hybrid_retrieve(question)

    print("\n=== HYBRID RETRIEVAL RESULTS ===")
    print(results.to_string(index=False))

if __name__ == "__main__":
    main()