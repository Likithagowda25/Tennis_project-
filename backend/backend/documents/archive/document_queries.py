from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent

CATALOG_FILE = BASE_DIR / "outputs" / "documents" / "document_catalog.xlsx"
EXTRACTION_FILE = BASE_DIR / "outputs" / "documents" / "document_text_extraction.xlsx"

def load_document_catalog():
    return pd.read_excel(CATALOG_FILE)

def load_document_extraction():
    return pd.read_excel(EXTRACTION_FILE)

def list_documents():
    df = load_document_catalog()
    cols = ["original_file_name", "display_title", "file_type", "main_topic", "keywords"]
    cols = [c for c in cols if c in df.columns]
    return df[cols]

def search_documents_by_topic(topic):
    df = load_document_catalog()

    topic = topic.lower()

    df["search_text"] = (
        df["main_topic"].astype(str) + " " +
        df["keywords"].astype(str) + " " +
        df["display_title"].astype(str)
    ).str.lower()

    result = df[df["search_text"].str.contains(topic, na=False)]

    if result.empty:
        return pd.DataFrame({"message": ["No matching documents found"]})

    return result[[
        "original_file_name",
        "display_title",
        "main_topic",
        "keywords",
        "can_answer_later"
    ]]

def search_documents_by_keyword(keyword):
    df = load_document_catalog()

    if "keywords" not in df.columns:
        return pd.DataFrame({"error": ["keywords column not found"]})

    result = df[df["keywords"].astype(str).str.lower().str.contains(keyword.lower(), na=False)]

    if result.empty:
        return pd.DataFrame({"message": ["No matching documents found"]})

    return result[[
        "original_file_name",
        "display_title",
        "main_topic",
        "keywords",
        "can_answer_later"
    ]]

def get_document_preview(file_name):
    df = load_document_extraction()

    if "original_file_name" not in df.columns:
        return pd.DataFrame({"error": ["original_file_name column not found"]})

    result = df[df["original_file_name"].astype(str) == file_name]

    if result.empty:
        return pd.DataFrame({"message": ["No matching document found"]})

    return result[["original_file_name", "file_type", "text_preview"]]