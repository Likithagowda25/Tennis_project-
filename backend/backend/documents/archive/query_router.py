import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "documents"))

from document_queries import (
    list_documents,
    search_documents_by_topic,
    search_documents_by_keyword,
    get_document_preview
)

def route_query(query_type, value=None):
    if query_type == "list_documents":
        return list_documents()

    elif query_type == "documents_by_topic":
        return search_documents_by_topic(value)

    elif query_type == "documents_by_keyword":
        return search_documents_by_keyword(value)

    elif query_type == "document_preview":
        return get_document_preview(value)

    else:
        return {"error": "Unknown query type"}