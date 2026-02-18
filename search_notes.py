import os
from pathlib import Path

import chromadb

# --- Configuration ---
NOTES_FOLDER = "./notes"
DB_FOLDER = "./notes_db"
COLLECTION_NAME = "my_notes"


def get_client():
    """Initialize ChromaDB with a local embedding model."""
    return chromadb.PersistentClient(path=DB_FOLDER)


def load_notes(folder):
    """Read all .txt and .md files from a folder."""
    notes = []
    folder_path = Path(folder)

    for file_path in folder_path.glob("**/*"):
        if file_path.suffix in [".txt", ".md"]:
            content = file_path.read_text(encoding="utf-8")
            notes.append(
                {"id": str(file_path), "content": content, "filename": file_path.name}
            )
            print(f"Loaded: {file_path.name}")

    return notes


def index_notes():
    """Index all notes into ChromaDB."""
    client = get_client()

    # Delete existing collection if it exists (fresh index)
    try:
        client.delete_collection(COLLECTION_NAME)
    except:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hf_model": "all-MiniLM-L6-v2"},  # Local embedding model
    )

    notes = load_notes(NOTES_FOLDER)

    if not notes:
        print(f"No notes found in {NOTES_FOLDER}")
        return

    # Add notes to the collection
    collection.add(
        ids=[note["id"] for note in notes],
        documents=[note["content"] for note in notes],
        metadatas=[{"filename": note["filename"]} for note in notes],
    )

    print(f"\n✓ Indexed {len(notes)} notes!")


def search(query, n_results=3):
    """Search notes and return matches."""
    client = get_client()

    try:
        collection = client.get_collection(COLLECTION_NAME)
    except:
        print("No index found. Run with 'index' first.")
        return

    results = collection.query(query_texts=[query], n_results=n_results)

    return results


def display_results(results):
    """Pretty print search results."""
    if not results["documents"][0]:
        print("No results found.")
        return

    print("\n" + "=" * 50)
    print("SEARCH RESULTS")
    print("=" * 50)

    for i, (doc, metadata, distance) in enumerate(
        zip(results["documents"][0], results["metadatas"][0], results["distances"][0])
    ):
        # Similarity score (lower distance = more similar)
        score = round(1 / (1 + distance), 2)

        # Truncate long documents for display
        preview = doc[:300] + "..." if len(doc) > 300 else doc

        print(f"\n📄 [{i + 1}] {metadata['filename']} (relevance: {score})")
        print("-" * 40)
        print(preview)

    print("\n" + "=" * 50)


def interactive_search():
    """Run interactive search loop."""
    print("\n🔍 Notes Search (type 'quit' to exit)")
    print("-" * 40)

    while True:
        query = input("\nSearch: ").strip()

        if query.lower() in ["quit", "exit", "q"]:
            break

        if not query:
            continue

        results = search(query)
        if results:
            display_results(results)


def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python search_notes.py index    - Index your notes")
        print("  python search_notes.py search   - Interactive search")
        return

    command = sys.argv[1].lower()

    if command == "index":
        index_notes()
    elif command == "search":
        interactive_search()
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
