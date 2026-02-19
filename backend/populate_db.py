import os
import sys
from dotenv import load_dotenv

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from models import DocumentChunk, Base  # Твоя модель та базовий клас

from services.docx_parser import DocxParser
from services.text_processor import TextProcessor
from services.vector_store import VectorStore, VectorStoreConfig
from openai import OpenAI
import logging
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
engine = create_engine("sqlite:///./db.sqlite3")
SessionLocal = sessionmaker(bind=engine)

# Якщо база ще не створена, створити таблиці
Base.metadata.create_all(bind=engine)

# Get API keys from environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PINECONE_API_KEY = os.getenv("PIPECONE_KEY")
PINECONE_ENVIRONMENT = "gcp-starter"
INDEX_NAME = "document-index"

async def populate_database():
    """Populate the vector database with document information."""
    try:
        logger.info("Initializing components...")
        # Initialize components
        doc_parser = DocxParser()
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
        text_processor = TextProcessor(openai_client)

        # Initialize VectorStore
        vector_store_config = VectorStoreConfig(
            api_key=PINECONE_API_KEY,
            environment=PINECONE_ENVIRONMENT,
            index_name=INDEX_NAME
        )
        vector_store = VectorStore(vector_store_config)

        # Process document
        logger.info("Processing document...")
        doc_parser.load_document("sales_regulation.docx")
        text = doc_parser.extract_text()
        tables = doc_parser.extract_tables()
        metadata = doc_parser.extract_metadata()
        
        # Chunk text
        logger.info("Chunking text...")
        chunks = text_processor.chunk_text(text)
        chunks = text_processor.chunk_text(text)

        # Створюємо сесію для бази
        db = SessionLocal()

        try:
            for chunk_text in chunks:
                chunk = DocumentChunk(content=chunk_text)
                db.add(chunk)
            db.commit()  # Зберігаємо всі chunks
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving chunks to DB: {e}")
            raise
        finally:
            db.close()

        # Generate embeddings
        logger.info("Generating embeddings...")
        embeddings = await text_processor.generate_embeddings(chunks)
        
        # Store embeddings
        logger.info("Storing embeddings in vector database...")
        await vector_store.upsert_vectors(embeddings)
        
        logger.info("Database population completed successfully!")
        return {
            "metadata": metadata,
            "tables": tables,
            "chunk_count": len(chunks)
        }
        
    except Exception as e:
        logger.error(f"Error populating database: {str(e)}")
        raise

if __name__ == "__main__":
    # Run the async function
    asyncio.run(populate_database()) 