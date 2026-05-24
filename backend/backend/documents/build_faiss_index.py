from pathlib import Path
import pandas as pd
import numpy as np
import faiss
import ast

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_FILE = BASE_DIR / "outputs" / "documents" / "document_embeddings.xlsx"
INDEX_FILE = BASE_DIR / "outputs" / "documents" / "faiss_index.bin"
METADATA_FILE = BASE_DIR / "outputs" / "documents" / "faiss_metadata.xlsx"

def parse_embedding(value):
    if isinstance(value, str):
        return np.array(ast.literal_eval(value), dtype="float32")
    return np.array(value, dtype="float32")

def main():
    df = pd.read_excel(INPUT_FILE)

    embeddings = np.vstack(df["embedding"].apply(parse_embedding).to_list()).astype("float32")

    # Normalize embeddings for cosine similarity using inner product
    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_FILE))

    metadata_df = df.drop(columns=["embedding"])
    metadata_df.to_excel(METADATA_FILE, index=False)

    print("\n=== FAISS INDEX CREATED ===")
    print(f"Total vectors indexed: {index.ntotal}")
    print(f"Embedding dimension: {dimension}")
    print(f"Index saved to: {INDEX_FILE}")
    print(f"Metadata saved to: {METADATA_FILE}")

if __name__ == "__main__":
    main()