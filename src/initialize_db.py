
from pathlib import Path

import chromadb

from src.chunking_v2 import load_and_chunk
from src.embeddings import embed_documents

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = PROJECT_ROOT / "storage" / "chroma_v2"

COLLECTION_NAME = "rag_v2_paragraph"


def initialize_database():
    db = chromadb.PersistentClient(path=str(DB_PATH))

    collection = db.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    if collection.count() > 0:
        print(
            f"Chroma collection already contains "
            f"{collection.count()} chunks. Skipping ingestion."
        )
        return

    chunks = []

    for filename in ["hr_policy.md", "it_policy.md"]:
        file_path = DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Policy document not found: {file_path}"
            )

        chunks.extend(load_and_chunk(file_path, filename))

    if not chunks:
        raise RuntimeError("No policy chunks were generated.")

    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_documents(texts)

    collection.add(
        ids=[chunk["id"] for chunk in chunks],
        documents=texts,
        embeddings=embeddings,
        metadatas=[
            {
                "source": chunk["source"],
                "section_id": chunk["section_id"],
                "section": chunk["section"],
            }
            for chunk in chunks
        ],
    )

    print(
        f"Successfully initialized Chroma with "
        f"{collection.count()} policy chunks."
    )


if __name__ == "__main__":
    initialize_database()
