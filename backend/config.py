import os
from dotenv import load_dotenv
from functools import lru_cache
from pathlib import Path

# Явно вказуємо шлях до .env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    def __init__(self):
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        self.OPENAI_MODEL = os.getenv("OPENAI_MODEL")
        self.SYSTEM_MESSAGE = os.getenv("SYSTEM_MESSAGE", "You are a helpful AI assistant.")
        
        # Pinecone settings
        self.PINECONE_KEY = os.getenv("PIPECONE_KEY")
        self.PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT")
        self.PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

        # Validate required settings
        required_settings = [
            "OPENAI_API_KEY",
            "PINECONE_KEY",
            "PINECONE_ENVIRONMENT",
            "PINECONE_INDEX_NAME"
        ]
        
        missing_settings = [setting for setting in required_settings if not getattr(self, setting)]
        if missing_settings:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_settings)}")

@lru_cache()
def get_settings():
    return Settings() 