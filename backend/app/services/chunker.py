def chunk_pages(
    pages: list[dict],
    metadata: dict,
    chunk_size: int = 150,
    overlap: int = 30
) -> list[dict]:
    """
    Divide extracted PDF pages into smaller text chunks.

    Each chunk retains its document metadata and page number.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be between 0 and chunk_size.")

    if not metadata.get("document_id"):
        raise ValueError("Document ID is required.")

    chunks = []
    chunk_index = 0

    step = chunk_size - overlap

    for page in pages:

        page_number = page["page_number"]
        words = page["text"].split()

        for start in range(0, len(words), step):

            end = start + chunk_size
            chunk_words = words[start:end]

            if not chunk_words:
                break

            chunk_index += 1

            chunk_text = " ".join(chunk_words)

            chunk = {
                **metadata,
                "chunk_id": f"{metadata['document_id']}_{chunk_index:04d}",
                "chunk_index": chunk_index,
                "page_number": page_number,
                "text": chunk_text
            }

            chunks.append(chunk)

            if end >= len(words):
                break

    return chunks