import json
from pathlib import Path

from backend.app.services.pdf_extractor import extract_text_from_pdf
from backend.app.services.chunker import chunk_pages
from backend.app.services.embedding_service import generate_embeddings


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = PROJECT_ROOT / "data" / "manifest.json"
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def load_manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def process_documents():
    manifest = load_manifest()

    all_chunks = []

    print("\nStarting document processing...\n")

    for document in manifest["documents"]:

        pdf_path = RAW_DIR / document["relative_path"]

        # Extract text from PDF
        pages = extract_text_from_pdf(str(pdf_path))

        # Generate chunks with metadata
        chunks = chunk_pages(pages, document)

        all_chunks.extend(chunks)

        print(
            f"{document['document_id']}: "
            f"{len(pages)} pages, {len(chunks)} chunks"
        )

    print("\nTotal chunks:", len(all_chunks))

    # Generate embeddings in one batch
    texts = [chunk["text"] for chunk in all_chunks]

    embeddings = generate_embeddings(texts)

    # Attach embeddings to their corresponding chunks
    for chunk, embedding in zip(all_chunks, embeddings):
        chunk["embedding"] = embedding

    return all_chunks


def main():
    chunks = process_documents()

    print("\n========== EMBEDDING RESULTS ==========")
    print("Total chunks:", len(chunks))
    print("Total embeddings:", sum("embedding" in c for c in chunks))

    if chunks:
        print("Embedding dimensions:", len(chunks[0]["embedding"]))
        print("First chunk:", chunks[0]["chunk_id"])
        print("First chunk page:", chunks[0]["page_number"])

    print("\nEmbedding generation completed successfully!")


if __name__ == "__main__":
    main()