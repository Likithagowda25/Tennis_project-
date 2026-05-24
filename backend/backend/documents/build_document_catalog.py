from pathlib import Path
import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer

BASE_DIR = Path(__file__).resolve().parent.parent.parent
INPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_text_extraction.xlsx"
OUTPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_catalog.xlsx"

TOPIC_LABELS = {
    "Wearable Technology": ["wearable", "sensor", "catapult", "accelerometer", "gyroscope", "gps"],
    "Stroke Detection": ["stroke", "forehand", "backhand", "serve", "detect", "algorithm"],
    "Movement Analysis": ["movement", "running", "footwork", "dynamic", "locomotion", "load"],
    "Serve Load Monitoring": ["serve", "volume", "distribution", "shoulder", "lumbar"],
    "Injury Prevention": ["injury", "lumbar", "fracture", "fatigue", "recovery", "risk"],
    "Periodisation": ["periodisation", "training", "competition", "tournament", "schedule", "weekly", "blocks"],
    "Competition Scheduling": ["ranking", "matches", "junior", "professional", "calendar", "tournament"],
    "Training Drill Analysis": ["drill", "technical", "accuracy", "defensive", "points", "match play"]
}

CUSTOM_STOPWORDS = [
    "the", "and", "for", "with", "this", "that", "from", "were", "have", "been",
    "their", "they", "using", "used", "into", "than", "also", "which", "these",
    "during", "between", "player", "players", "tennis", "research", "study", "paper",
    "data", "journal", "sports", "science", "article", "published", "received", "accepted",
    "full", "terms", "conditions", "access", "found", "citation", "copyright",
    "available", "online", "author", "issue", "vol", "volume", "pages", "et", "al",
    "min", "mins", "fh", "bh", "speci", "tm", "hr", "left", "right", "primarily",
    "mostly", "also", "poor", "high", "low", "one", "two", "three", "four", "five",
    "using", "based", "within", "across", "among", "however", "therefore", "because",
    "table", "figure", "fig", "doi"
]

BAD_TITLE_PHRASES = [
    "full terms",
    "conditions of access",
    "citation:",
    "copyright",
    "published",
    "received",
    "accepted",
    "license",
    "journal",
    "doi"
]

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def extract_year(text):
    years = re.findall(r"\b(20\d{2}|19\d{2})\b", str(text))
    return years[0] if years else ""

def guess_title(original_file_name, text_preview):
    lines = [line.strip() for line in str(text_preview).split("\n") if line.strip()]

    for line in lines[:15]:
        low = line.lower()

        if any(phrase in low for phrase in BAD_TITLE_PHRASES):
            continue

        if not (20 <= len(line) <= 180):
            continue

        # Prefer title-like lines
        if line.count(" ") >= 3:
            return line

    return Path(original_file_name).stem.replace("_", " ")

def extract_tfidf_keywords(texts, top_n=5):
    cleaned_texts = [clean_text(t) for t in texts]

    vectorizer = TfidfVectorizer(
        stop_words=CUSTOM_STOPWORDS,
        max_features=1200,
        ngram_range=(1, 2),
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]+\b"
    )

    tfidf_matrix = vectorizer.fit_transform(cleaned_texts)
    feature_names = vectorizer.get_feature_names_out()

    all_keywords = []

    for i in range(tfidf_matrix.shape[0]):
        row = tfidf_matrix[i].toarray().flatten()
        top_indices = row.argsort()[::-1]

        keywords = []
        for idx in top_indices:
            if row[idx] <= 0:
                continue

            kw = feature_names[idx].strip()

            # extra cleanup
            if len(kw) < 3:
                continue
            if kw in CUSTOM_STOPWORDS:
                continue
            if re.fullmatch(r"[a-z]{1,2}", kw):
                continue

            keywords.append(kw)

            if len(keywords) == top_n:
                break

        all_keywords.append(keywords)

    return all_keywords

def assign_broad_topic(title, keywords, text_preview):
    title_text = clean_text(title)
    keyword_text = clean_text(" ".join(keywords))
    preview_text = clean_text(text_preview)

    scores = {}

    for topic, anchor_words in TOPIC_LABELS.items():
        score = 0

        for word in anchor_words:
            # highest weight for title
            score += title_text.count(word) * 5
            # medium weight for keywords
            score += keyword_text.count(word) * 3
            # lowest weight for preview body text
            score += preview_text.count(word)

        scores[topic] = score

    best_topic = max(scores, key=scores.get)
    return best_topic if scores[best_topic] > 0 else "General Performance Analytics"

def generate_questions(topic):
    return " | ".join([
        f"What does this document say about {topic}?",
        f"How can coaches use insights from {topic}?",
        f"Why is {topic} important in tennis?"
    ])

def main():
    df = pd.read_excel(INPUT_FILE)

    if df.empty:
        print("No documents found in input file.")
        return

    text_previews = df["text_preview"].fillna("").tolist()
    keyword_lists = extract_tfidf_keywords(text_previews, top_n=5)

    rows = []

    for idx, row in df.iterrows():
        original_file_name = row["original_file_name"]
        file_type = row["file_type"]
        text_preview = row["text_preview"]

        title = guess_title(original_file_name, text_preview)
        year = extract_year(text_preview)
        keywords = keyword_lists[idx]
        topic = assign_broad_topic(title, keywords, text_preview)
        questions = generate_questions(topic)

        rows.append({
            "original_file_name": original_file_name,
            "display_title": title,
            "file_type": file_type,
            "year": year,
            "main_topic": topic,
            "keywords": ", ".join(keywords),
            "can_answer_later": questions,
            "status": "auto_generated_refined"
        })

    catalog_df = pd.DataFrame(rows)
    catalog_df.to_excel(OUTPUT_FILE, index=False)

    print("\n=== Refined Document Catalog ===")
    print(catalog_df[["original_file_name", "display_title", "main_topic", "keywords"]].to_string(index=False))
    print(f"\nSaved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()