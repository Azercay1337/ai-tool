from openai import OpenAI
from config import get_settings
from pinecone import Pinecone
import re
import os
from pathlib import Path
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import AiSystemSettings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Явно вказуємо шлях до .env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_STRING")
# SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:password@db/db'
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Load environment variables from .env file

# Initialize a Pinecone client with your API key
try:
    pc = Pinecone(api_key=os.getenv("PIPECONE_KEY"))
    logger.info("Pinecone client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Pinecone client: {str(e)}")
    raise

settings = get_settings()
try:
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    logger.info("OpenAI client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize OpenAI client: {str(e)}")
    raise

# System message to guide the model's behavior
SYSTEM_MESSAGE = """Ты личный помощник для компании "X".
Твоя задача:
1. Проводить онбординг новых сейлз менеджеров и помогать им осваиваться в компании
2. К каждому сообщению сейлза будет добавлена информация из базы знаний компании. Старайся в первую очередь использовать эту информацию для ответов на вопросы
3. Вести себя профессионально и дружелюбно
4. Если не знаешь ответа, скажи, что не знаешь
5. Если сейлз спрашивает про какой-то другой вопрос, скажи, что ты можешь помогать только в рамках онбординга
"""

def preprocess_message(message: str) -> str:
    try:
        if not message or not isinstance(message, str):
            raise ValueError("Message must be a non-empty string")
            
        # Target the index
        dense_index = pc.Index("dense-index")
        
        reranked_results = dense_index.search(
            namespace="example-namespace",
            query={
                "top_k": 5,
                "inputs": {
                    'text': message
                }
            },
            rerank={
                "model": "bge-reranker-v2-m3",
                "top_n": 5,
                "rank_fields": ["chunk_text"]
            }   
        )
        
        if not reranked_results or 'result' not in reranked_results or 'hits' not in reranked_results['result']:
            logger.warning("No results found in Pinecone search")
            return message.strip()
            
        bd_info = [hit['fields']['chunk_text'] for hit in reranked_results['result']['hits'][:4]]
        return message.strip() + "\n\n Additional information:\n" + "\n".join(bd_info)
    except Exception as e:
        logger.error(f"Error in preprocess_message: {str(e)}")
        return message.strip()

async def get_openai_response(message: str) -> str:
    """
    Get a response from OpenAI's chat completion API.
    
    Args:
        message (str): The user's message to process
        
    Returns:
        str: The AI's response
    """
    try:
        # Preprocess the message
        processed_message = preprocess_message(message)
        logger.info(f"Processed message: {processed_message[:100]}...")  # Log first 100 chars
        db = SessionLocal()
        try:
            system_settings = db.query(AiSystemSettings).first()
        except Exception as e:
            db.rollback()
            logger.error(f"Error saving chunks to DB: {e}")
            raise
        finally:
            db.close()

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_settings.content},
                {"role": "user", "content": processed_message}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error in get_openai_response: {str(e)}")
        raise Exception(f"Error getting OpenAI response: {str(e)}") 