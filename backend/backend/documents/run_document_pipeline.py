import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DOCUMENTS_DIR = BASE_DIR / "backend" / "documents"

PIPELINE_STEPS = [
    ("Extract document text", "document_extractor.py"),
    ("Build document catalog", "build_document_catalog.py"),
    ("Create semantic chunks", "chunk_documents.py"),
    ("Generate embeddings", "embed_chunks.py"),
    ("Build FAISS index", "build_faiss_index.py"),
]

def run_step(step_name, script_name):
    script_path = DOCUMENTS_DIR / script_name

    print(f"\n=== {step_name} ===")
    print(f"Running: {script_path}")

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR
    )

    if result.returncode != 0:
        print(f"\n Failed at step: {step_name}")
        sys.exit(result.returncode)

    print(f" Completed: {step_name}")

def main():
    print("\n🚀 Starting Document Processing Pipeline")

    for step_name, script_name in PIPELINE_STEPS:
        run_step(step_name, script_name)

    print("\n Full document pipeline completed successfully.")
    print("You can now run:")
    print("python backend/documents/generate_answer.py")

if __name__ == "__main__":
    main()