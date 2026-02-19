from sqlalchemy import Column, Integer, String, Text, DateTime  # Add DateTime
from datetime import datetime  # Import datetime
from database import Base

class Document(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    tags = Column(Text, nullable=True, default="")


class AiSystemSettings(Base):
    __tablename__ = "ai_system_settings"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)


class Messages(Base):
    __tablename__ = "massages"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    answer = Column(Text, nullable=True) 
    user = Column(String(100), nullable=False)
    datetime = Column(DateTime, nullable=False, default=datetime.utcnow)  # New field
    
