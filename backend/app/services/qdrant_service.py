from pathlib import Path

from qdrant_client import QdrantClient, models


PROJECT_ROOT = Path(__file__).resolve().parents[3]

STORAGE_PATH = PROJECT_ROOT / "data" / "vector_store"

COLLECTION_NAME = "secure_documents"

VECTOR_SIZE = 384


def get_qdrant_client() -> QdrantClient:
    """
    Create a persistent local Qdrant client.
    """

    STORAGE_PATH.mkdir(parents=True, exist_ok=True)

    return QdrantClient(path=str(STORAGE_PATH))


def create_collection(client: QdrantClient):
    """
    Create the document collection if it doesn't exist.
    """

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

        print(f"Collection '{COLLECTION_NAME}' created.")

    else:
        print(f"Collection '{COLLECTION_NAME}' already exists.")