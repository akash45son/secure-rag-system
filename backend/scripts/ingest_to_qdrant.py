import uuid

from qdrant_client import models

from backend.scripts.generate_embeddings import process_documents

from backend.app.services.qdrant_service import (
    get_qdrant_client,
    COLLECTION_NAME
)


def ingest_documents():

    # Generate chunks and their embeddings
    chunks = process_documents()

    points = []

    for chunk in chunks:

        # Generate a stable UUID for every chunk
        point_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                chunk["chunk_id"]
            )
        )

        # Keep all metadata and text in the payload
        payload = {
            key: value
            for key, value in chunk.items()
            if key != "embedding"
        }

        point = models.PointStruct(
            id=point_id,
            vector=chunk["embedding"],
            payload=payload
        )

        points.append(point)

    # Connect to Qdrant
    client = get_qdrant_client()

    try:
        # Insert or update points
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )

        # Verify stored points
        collection_info = client.get_collection(COLLECTION_NAME)

        print("\n========== INGESTION RESULTS ==========")
        print("Chunks processed:", len(chunks))
        print("Points uploaded:", len(points))
        print("Points stored:", collection_info.points_count)

    finally:
        client.close()


if __name__ == "__main__":
    ingest_documents()