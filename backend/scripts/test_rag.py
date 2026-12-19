from backend.app.services.retrieval_service import search_documents
from backend.app.services.llm_service import generate_answer


def main():

    question = "How many annual leaves can employees take?"

    print("\nQuestion:", question)

    # Step 1: Retrieve relevant chunks
    print("\nSearching documents...")

    retrieved_chunks = search_documents(
        question=question,
        limit=5
    )

    print("Retrieved chunks:", len(retrieved_chunks))

    # Step 2: Generate structured answer
    print("\nGenerating answer...")

    response = generate_answer(
        question=question,
        retrieved_chunks=retrieved_chunks
    )

    # Step 3: Display response
    print("\n========== RAG RESPONSE ==========")

    print("\nAnswer:")
    print(response["answer"])

    print("\nStatus:")
    print(response["status"])

    print("\nSources:")

    for source in response["sources"]:

        print(
            f"Document: {source['document_id']} | "
            f"Page: {source['page_number']} | "
            f"Score: {source['score']}"
        )


if __name__ == "__main__":
    main()