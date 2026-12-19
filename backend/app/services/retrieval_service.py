from backend.app.services.embedding_service import generate_embeddings

from backend.app.services.qdrant_service import (
    get_qdrant_client,
    COLLECTION_NAME
)


def search_documents(
    question: str,
    limit: int = 5,
    min_score: float = 0.25
) -> list[dict]:
    """
    Search Qdrant for document chunks relevant to a question.
    """

    if not question.strip():
        raise ValueError("Search question cannot be empty.")

    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    # Convert employee question into an embedding
    query_embedding = generate_embeddings([question])[0]

    # Connect to Qdrant
    client = get_qdrant_client()

    try:
        # Search for semantically similar document chunks
        response = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding,
            limit=limit,
            with_payload=True
        )

        results = []

        for point in response.points:

            if point.score < min_score:
                continue

            results.append({
                "score": point.score,
                "text": point.payload.get("text"),
                "document_id": point.payload.get("document_id"),
                "page_number": point.payload.get("page_number"),
                "department": point.payload.get("department"),
                "access_level": point.payload.get("access_level")
            })

        return results

    finally:
        client.close()