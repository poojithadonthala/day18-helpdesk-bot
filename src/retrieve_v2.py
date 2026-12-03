
import chromadb

from src.embeddings import embed_queries

DB_PATH = "storage/chroma_v2"
COLLECTION_NAME = "rag_v2_paragraph"


def retrieve(question, top_k=3):
    db = chromadb.PersistentClient(path=DB_PATH)
    collection = db.get_collection(COLLECTION_NAME)

    query_embedding = embed_queries([question])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    retrieved = []

    for i in range(len(results["ids"][0])):
        retrieved.append({
            "id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "section_id": results["metadatas"][0][i]["section_id"],
            "distance": results["distances"][0][i]
        })

    return retrieved


if __name__ == "__main__":
    questions = [
        "How many unused casual leaves can be carried forward?",
        "What is the minimum password length required?",
        "What should employees do when they receive a suspicious email attachment?"
    ]

    for question in questions:
        print("\nQUESTION:", question)

        for rank, result in enumerate(retrieve(question), 1):
            print(f"\nRank {rank}")
            print("Chunk:", result["id"])
            print("Section:", result["section_id"])
            print("Distance:", round(result["distance"], 4))
            print("Text:", result["text"])

