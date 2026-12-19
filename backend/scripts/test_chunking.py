import json
from pathlib import Path

from backend.app.services.pdf_extractor import extract_text_from_pdf
from backend.app.services.chunker import chunk_pages


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = PROJECT_ROOT / "data" / "manifest.json"
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def main():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    total_chunks = 0

    print("\nDOCUMENT PROCESSING RESULTS")
    print("-" * 45)

    for document in manifest["documents"]:

        pdf_path = RAW_DIR / document["relative_path"]

        pages = extract_text_from_pdf(str(pdf_path))
        chunks = chunk_pages(pages, document)

        total_chunks += len(chunks)

        print(
            f"{document['document_id']}: "
            f"{len(pages)} pages, {len(chunks)} chunks"
        )

    print("-" * 45)
    print("Total documents:", len(manifest["documents"]))
    print("Total chunks:", total_chunks)


if __name__ == "__main__":
    main()