from backend.app.services.retrieval_service import search_documents


def main():

    question = "How many annual leaves can employees take?"

    print("\nQuestion:", question)
    print("\nSearching relevant documents...\n")

    results = search_documents(question, limit=5)

    for index, result in enumerate(results, start=1):

        print(f"\n========== RESULT {index} ==========")

        print("Similarity Score:", round(result["score"], 4))
        print("Document ID:", result["document_id"])
        print("Page Number:", result["page_number"])
        print("Department:", result["department"])
        print("Access Level:", result["access_level"])

        print("\nRetrieved Text:")
        print(result["text"][:500])


if __name__ == "__main__":
    main()