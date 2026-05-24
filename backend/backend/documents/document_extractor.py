from pathlib import Path
from pypdf import PdfReader
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent

PDF_DIR = BASE_DIR / "data" / "documents" / "raw" / "pdf"
PPT_DIR = BASE_DIR / "data" / "documents" / "raw" / "ppt"
VIDEO_DIR = BASE_DIR / "data" / "documents" / "raw" / "video"

OUTPUT_DIR = BASE_DIR / "outputs" / "documents"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def extract_pdf_text(pdf_path):
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages[:5]:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        text = f"ERROR: {e}"
    return text.strip()

def extract_ppt_text(ppt_path):
    import zipfile
    import xml.etree.ElementTree as ET

    text = ""
    try:
        with zipfile.ZipFile(ppt_path, "r") as z:
            slide_files = sorted(
                [
                    name for name in z.namelist()
                    if name.startswith("ppt/slides/slide") and name.endswith(".xml")
                ]
            )

            for slide_file in slide_files:
                with z.open(slide_file) as f:
                    tree = ET.parse(f)
                    root = tree.getroot()

                    for elem in root.iter():
                        if elem.text and elem.text.strip():
                            text += elem.text.strip() + "\n"

    except Exception as e:
        text = f"ERROR: {e}"

    return text.strip()

def main():
    rows = []

    for pdf_file in PDF_DIR.glob("*.pdf"):
        rows.append({
            "original_file_name": pdf_file.name,
            "file_type": "PDF",
            "text_preview": extract_pdf_text(pdf_file)
        })

    for ppt_file in PPT_DIR.glob("*.pptx"):
        rows.append({
            "original_file_name": ppt_file.name,
            "file_type": "PPTX",
            "text_preview": extract_ppt_text(ppt_file)
        })

    for video_file in VIDEO_DIR.glob("*"):
        rows.append({
            "original_file_name": video_file.name,
            "file_type": "VIDEO",
            "text_preview": "video file"
        })

    df = pd.DataFrame(rows)
    output_file = OUTPUT_DIR / "document_text_extraction.xlsx"
    df.to_excel(output_file, index=False)

    print("\n=== Extracted Documents Preview ===")
    print(df[["original_file_name", "file_type"]].to_string(index=False))
    print(f"\nSaved to: {output_file}")

if __name__ == "__main__":
    main()