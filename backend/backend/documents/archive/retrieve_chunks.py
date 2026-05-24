from pathlib import Path
import pandas as pd
import json
import numpy as np
import re
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent.parent
EMBEDDING_FILE = BASE_DIR / "outputs" / "documents" / "document_chunk_embeddings.xlsx"
CATALOG_FILE = BASE_DIR / "outputs" / "documents" / "document_catalog.xlsx"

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

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)

def load_data():
    chunk_df = pd.read_excel(EMBEDDING_FILE)
    catalog_df = pd.read_excel(CATALOG_FILE)

    chunk_df["embedding"] = chunk_df["embedding"].apply(json.loads)

    merged_df = chunk_df.merge(
        catalog_df[["original_file_name", "display_title", "main_topic", "keywords"]],
        on="original_file_name",
        how="left",
        suffixes=("", "_catalog")
    )

    if "display_title_catalog" in merged_df.columns:
        merged_df["display_title"] = merged_df["display_title_catalog"].fillna(merged_df["display_title"])
        merged_df.drop(columns=["display_title_catalog"], inplace=True)

    if "main_topic_catalog" in merged_df.columns:
        merged_df["main_topic"] = merged_df["main_topic_catalog"].fillna(merged_df["main_topic"])
        merged_df.drop(columns=["main_topic_catalog"], inplace=True)

    return merged_df

def extract_query_terms(question):
    q = clean_text(question)
    words = q.split()

    stopwords = {
        "what", "does", "the", "about", "in", "is", "are", "of", "and", "how",
        "can", "why", "for", "with", "to", "a", "an", "on", "from", "that",
        "this", "it", "be", "by", "or", "any", "me", "show", "tell", "increase",
        "increases"
    }

    return [w for w in words if len(w) > 2 and w not in stopwords]

def expand_query(question):
    question_clean = clean_text(question)
    expanded_parts = [question_clean]

    for phrase, expansions in QUERY_EXPANSION_MAP.items():
        if phrase in question_clean:
            expanded_parts.extend(expansions)

    return " ".join(expanded_parts)

def metadata_boost(question, row):
    question_terms = extract_query_terms(question)

    title_text = clean_text(row.get("display_title", ""))
    topic_text = clean_text(row.get("main_topic", ""))
    keyword_text = clean_text(row.get("keywords", ""))
    chunk_text = clean_text(row.get("chunk_text", ""))

    boost = 0.0

    for term in question_terms:
        if term in topic_text:
            boost += 0.12
        if term in title_text:
            boost += 0.10
        if term in keyword_text:
            boost += 0.08
        if term in chunk_text:
            boost += 0.04

    # Additional domain boosts
    if "lower" in question_terms or "back" in question_terms or "injury" in question_terms:
        if "lumbar" in title_text or "lumbar" in topic_text or "lumbar" in keyword_text or "lumbar" in chunk_text:
            boost += 0.20
        if "injury" in topic_text or "risk" in topic_text or "injury" in keyword_text or "risk" in keyword_text:
            boost += 0.12
        if "stress fracture" in chunk_text or "bone stress" in chunk_text:
            boost += 0.18

    if "serve" in question_terms:
        if "serve" in title_text or "serve" in topic_text or "serve" in keyword_text or "serve" in chunk_text:
            boost += 0.15

    if "wearable" in question_terms:
        if "wearable" in title_text or "wearable" in topic_text or "sensor" in keyword_text:
            boost += 0.15

    return boost

def retrieve_top_chunks(question, top_k=TOP_K):
    df = load_data()
    model = SentenceTransformer(MODEL_NAME)

    expanded_question = expand_query(question)
    question_embedding = model.encode(expanded_question, convert_to_numpy=True)

    semantic_scores = []
    boosted_scores = []

    for _, row in df.iterrows():
        sim = cosine_similarity(question_embedding, row["embedding"])
        boost = metadata_boost(expanded_question, row)
        final_score = sim + boost

        semantic_scores.append(sim)
        boosted_scores.append(final_score)

    df["semantic_score"] = semantic_scores
    df["final_score"] = boosted_scores

    result = df.sort_values(by="final_score", ascending=False).head(top_k)

    return result[[
        "original_file_name",
        "display_title",
        "main_topic",
        "chunk_id",
        "chunk_text",
        "semantic_score",
        "final_score"
    ]]

def main():
    question = input("Enter your question: ").strip()

    if not question:
        print("No question entered.")
        return

    results = retrieve_top_chunks(question)

    print("\n=== TOP RETRIEVED CHUNKS ===")
    print(results.to_string(index=False))

if __name__ == "__main__":
    main()