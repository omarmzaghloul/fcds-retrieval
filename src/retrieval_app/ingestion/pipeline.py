from retrieval_app.core.config import Settings                  
from retrieval_app.core.embeddings import EmbeddingModel
from retrieval_app.core.vector_store import VectorStore
from retrieval_app.ingestion.chunking import chunk_articles
from retrieval_app.ingestion.parser import load_markdown


def run_ingestion() -> None:
    settings = Settings()
    markdown = load_markdown(settings)
    chunks = chunk_articles(markdown)
    if not chunks:
        raise ValueError(
            "No article headings were detected in the Markdown; "
            "the Qdrant collection has not been changed."
        )
    print(f"Detected {len(chunks)} articles.")
    
    print(f"Loading embedding model: {settings.embedding_model}")
    embeddings = EmbeddingModel(settings.embedding_model)
    
    print("Embedding articles...")
    vectors = embeddings.embed_documents([chunk.text for chunk in chunks])

    store = VectorStore(
        settings.qdrant_path, settings.qdrant_collection, embeddings.dimension
    )
    try:
        print(f"Rebuilding Qdrant collection: {settings.qdrant_collection}")
        store.recreate_collection()
        store.insert_chunks(chunks, vectors)
    finally:
        store.close()
    print(f"Stored {len(chunks)} article chunks.")
