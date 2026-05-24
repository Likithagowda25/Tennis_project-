from pathlib import Path
import pandas as pd
import re

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_text_extraction.xlsx"
CATALOG_FILE = BASE_DIR / "outputs" / "documents" / "document_catalog.xlsx"
OUTPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_chunks.xlsx"

MIN_CHUNK_WORDS = 80
MAX_CHUNK_WORDS = 220
OVERLAP_WORDS = 40

def clean_text(text):
    text = str(text)
    text = re.sub(r"\n{2,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()

def split_into_paragraphs(text):
    text = clean_text(text)
    paragraphs = re.split(r"\n\s*\n", text)
    return [p.strip() for p in paragraphs if len(p.strip()) > 20]

def split_into_sentences(text):
    text = clean_text(text)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if len(s.strip()) > 10]

def word_count(text):
    return len(str(text).split())

def split_large_text(text, max_words=MAX_CHUNK_WORDS, overlap_words=OVERLAP_WORDS):
    sentences = split_into_sentences(text)

    chunks = []
    current = []
    current_words = 0

    for sentence in sentences:
        sentence_words = word_count(sentence)

        if current_words + sentence_words > max_words and current:
            chunk_text = " ".join(current).strip()
            chunks.append(chunk_text)

            overlap = " ".join(chunk_text.split()[-overlap_words:])
            current = [overlap, sentence]
            current_words = word_count(overlap) + sentence_words
        else:
            current.append(sentence)
            current_words += sentence_words

    if current:
        chunks.append(" ".join(current).strip())

    return chunks

def create_semantic_chunks(text):
    paragraphs = split_into_paragraphs(text)

    chunks = []
    current_chunk = []
    current_words = 0

    for paragraph in paragraphs:
        p_words = word_count(paragraph)

        # If paragraph is too large, split internally by sentences
        if p_words > MAX_CHUNK_WORDS:
            if current_chunk:
                chunks.append(" ".join(current_chunk).strip())
                current_chunk = []
                current_words = 0

            chunks.extend(split_large_text(paragraph))
            continue

        # Group smaller paragraphs together until max size reached
        if current_words + p_words <= MAX_CHUNK_WORDS:
            current_chunk.append(paragraph)
            current_words += p_words
        else:
            if current_chunk:
                chunks.append(" ".join(current_chunk).strip())

            overlap = ""
            if chunks:
                overlap = " ".join(chunks[-1].split()[-OVERLAP_WORDS:])

            current_chunk = [overlap, paragraph] if overlap else [paragraph]
            current_words = word_count(" ".join(current_chunk))

    if current_chunk:
        chunks.append(" ".join(current_chunk).strip())

    # Remove very tiny chunks by merging with previous chunk
    cleaned_chunks = []
    for chunk in chunks:
        if word_count(chunk) < MIN_CHUNK_WORDS and cleaned_chunks:
            cleaned_chunks[-1] = cleaned_chunks[-1] + " " + chunk
        else:
            cleaned_chunks.append(chunk)

    return cleaned_chunks

def main():
    extraction_df = pd.read_excel(INPUT_FILE)
    catalog_df = pd.read_excel(CATALOG_FILE)

    merged_df = extraction_df.merge(
        catalog_df[["original_file_name", "display_title", "main_topic"]],
        on="original_file_name",
        how="left"
    )

    rows = []

    for _, row in merged_df.iterrows():
        file_name = row["original_file_name"]
        title = row.get("display_title", "")
        file_type = row.get("file_type", "")
        topic = row.get("main_topic", "")
        text = row.get("text_preview", "")

        chunks = create_semantic_chunks(text)

        for idx, chunk in enumerate(chunks, start=1):
            rows.append({
                "original_file_name": file_name,
                "display_title": title,
                "file_type": file_type,
                "main_topic": topic,
                "chunk_id": idx,
                "chunk_word_count": word_count(chunk),
                "chunk_text": chunk
            })

    chunk_df = pd.DataFrame(rows)
    chunk_df.to_excel(OUTPUT_FILE, index=False)

    print("\n=== Semantic Chunks Created ===")
    print(chunk_df[["original_file_name", "chunk_id", "chunk_word_count", "main_topic"]].head(20).to_string(index=False))

    print("\n=== Chunk Count Per Document ===")
    print(chunk_df.groupby("original_file_name")["chunk_id"].count().to_string())

    print(f"\nTotal chunks created: {len(chunk_df)}")
    print(f"Saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()