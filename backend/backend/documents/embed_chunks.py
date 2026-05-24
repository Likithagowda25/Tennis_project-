from pathlib import Path
import pandas as pd
from sentence_transformers import SentenceTransformer
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_chunks.xlsx"
OUTPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_embeddings.xlsx"

MODEL_NAME = "all-MiniLM-L6-v2"

def main():
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)
    print("Loaded embedding model..!")

    df = pd.read_excel(INPUT_FILE)

    print(f"Total chunks: {len(df)}")

    texts = df["chunk_text"].fillna("").tolist()

    print("Generating embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True)

    df["embedding"] = [emb.tolist() for emb in embeddings]

    df.to_excel(OUTPUT_FILE, index=False)

    print("\n=== Embeddings Generated ===")
    print(f"Saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()