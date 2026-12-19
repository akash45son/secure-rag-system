from backend.app.services.qdrant_service import (
    get_qdrant_client,
    create_collection,
    COLLECTION_NAME
)


def main():
    client = get_qdrant_client()

    try:
        # Create collection if it doesn't exist
        create_collection(client)

        # Retrieve collection information
        collection_info = client.get_collection(COLLECTION_NAME)

        print("\n========== QDRANT TEST ==========")
        print("Connection: Successful")
        print("Collection:", COLLECTION_NAME)
        print("Vector dimensions:", collection_info.config.params.vectors.size)
        print("Stored points:", collection_info.points_count)

    finally:
        client.close()


if __name__ == "__main__":
    main()