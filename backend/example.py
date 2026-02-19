import os
from dotenv import load_dotenv
from services.vector_store import VectorStore, VectorStoreConfig
from dotenv import load_dotenv
from pathlib import Path

# Явно вказуємо шлях до .env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Get Pinecone API key from environment variables
PINECONE_API_KEY = os.getenv("PIPECONE_KEY")
PINECONE_ENVIRONMENT = "gcp-starter"  # Adjust based on your Pinecone environment
INDEX_NAME = "document-index"

# Initialize VectorStore
vector_store_config = VectorStoreConfig(
    api_key=PINECONE_API_KEY,
    environment=PINECONE_ENVIRONMENT,
    index_name=INDEX_NAME
)

vector_store = VectorStore(vector_store_config)

# Example usage
async def main():
    # Example vectors to upsert
    vectors = [
        {"embedding": [0.1, 0.2, 0.3], "metadata": {"text": "Sample text 1"}},
        {"embedding": [0.4, 0.5, 0.6], "metadata": {"text": "Sample text 2"}}
    ]

    # Upsert vectors
    await vector_store.upsert_vectors(vectors)
    print("Vectors upserted successfully.")

    # Example query
    query_vector = [0.1, 0.2, 0.3]
    results = await vector_store.query_vectors(query_vector, top_k=2)
    print("Query results:", results)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main()) 