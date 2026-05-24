from pathlib import Path
import pandas as pd
import numpy as np
import faiss
import re
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INDEX_FILE = BASE_DIR / "outputs" / "documents" / "faiss_index.bin"
METADATA_FILE = BASE_DIR / "outputs" / "documents" / "faiss_metadata.xlsx"

MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 5

QUERY_EXPANSION_MAP = {
    "lower back": ["lumbar", "spine", "lumbar spine"],
    "back": ["lumbar", "spine"],
    "injury": ["risk", "stress fracture", "bone stress", "recovery", "fatigue"],
    "injury risk": ["stress fracture", "bone stress", "recovery", "fatigue"],
    "serve": ["serve load", "serving", "stroke load"],
    "wearable": ["sensor", "catapult", "accelerometer", "gps"],
    "movement": ["footwork", "running", "locomotion", "dynamic load"],
    "training": ["drill", "practice", "session"],
    "competition": ["tournament", "match-play", "calendar", "schedule"],
}

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def expand_query(question):
    question_clean = clean_text(question)
    expanded_parts = [question_clean]

    for phrase, expansions in QUERY_EXPANSION_MAP.items():
        if phrase in question_clean:
            expanded_parts.extend(expansions)

    return " ".join(expanded_parts)

def load_faiss_data():
    index = faiss.read_index(str(INDEX_FILE))
    metadata_df = pd.read_excel(METADATA_FILE)
    return index, metadata_df

def retrieve_top_chunks(question, top_k=TOP_K):
    index, metadata_df = load_faiss_data()

    model = SentenceTransformer(MODEL_NAME)

    expanded_question = expand_query(question)
    query_embedding = model.encode([expanded_question], convert_to_numpy=True).astype("float32")

    # Normalize query vector because index uses normalized vectors + inner product
    faiss.normalize_L2(query_embedding)

    scores, indices = index.search(query_embedding, top_k)

    result_rows = []

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        row = metadata_df.iloc[idx].copy()
        row["similarity_score"] = float(score)
        result_rows.append(row)

    if not result_rows:
        return pd.DataFrame({"message": ["No matching chunks found"]})

    results = pd.DataFrame(result_rows)

    return results[[
        "original_file_name",
        "display_title",
        "main_topic",
        "chunk_id",
        "chunk_text",
        "similarity_score"
    ]]

def main():
    question = input("Enter your question: ").strip()

    if not question:
        print("No question entered.")
        return

    results = retrieve_top_chunks(question)

    print("\n=== FAISS RETRIEVED CHUNKS ===")
    print(results.to_string(index=False))

if __name__ == "__main__":
    main()