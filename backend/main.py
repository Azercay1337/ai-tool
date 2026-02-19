import os

from fastapi import FastAPI, HTTPException, Depends, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pinecone import Pinecone
from typing import List

from sqlalchemy.orm import Session
from PIL import Image
import pytesseract
import io
from services.text_processor import sync_documents_to_pinecone
from models import *
from schemas import *
from database import Base, engine, SessionLocal
from config import get_settings
from services.openai_service import get_openai_response
from fastapi import FastAPI
from dotenv import load_dotenv
from pathlib import Path

# Явно вказуємо шлях до .env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

settings = get_settings()
app = FastAPI(title="OpenAI Tools API", swagger_ui_parameters={"syntaxHighlight": False})
Base.metadata.create_all(bind=engine)

# Залежність
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to OpenAI Tools API"}

@app.post("/api/message")
async def process_user_message(
    content: str = Form(...),
    user: str = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    try:
        extracted_text = ""
        
        if image is not None:
            image_bytes = await image.read()
            pil_image = Image.open(io.BytesIO(image_bytes))
            extracted_text = pytesseract.image_to_string(pil_image, lang='ukr+rus+eng')

        full_prompt = content
        if extracted_text:
            full_prompt += "\n\nТакож проаналізуй інформацію з картинки:\n `" + extracted_text + "`"

        response = await get_openai_response(full_prompt)

        new_message = Messages(content=full_prompt, user=user, answer=response)
        db.add(new_message)
        db.commit()
        db.refresh(new_message)

        return {
            "status": "success",
            "message": new_message
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/documents", response_model=DocumentOut)
def create_document(doc: DocumentCreate, db: Session = Depends(get_db)):
    new_doc = Document(content=doc.content, category=doc.category, tags=doc.tags)
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)
    sync_documents_to_pinecone(db)
    return new_doc

# Read documents
@app.get("/documents", response_model=List[DocumentOut])
def read_documents(db: Session = Depends(get_db)):
    return db.query(Document).all()

# Update document
@app.put("/documents/{doc_id}", response_model=DocumentOut)
def update_document(doc_id: int, doc: DocumentUpdate, db: Session = Depends(get_db)):
    db_doc = db.query(Document).filter(Document.id == doc_id).first()
    if not db_doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db_doc.content = doc.content
    db_doc.category = doc.category
    db.commit()
    db.refresh(db_doc)
    sync_documents_to_pinecone(db)
    return db_doc

# Delete document
@app.delete("/documents/{doc_id}")
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    db_doc = db.query(Document).filter(Document.id == doc_id).first()
    if not db_doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(db_doc)
    db.commit()
    # Спочатку видаляємо вектор з Pinecone
    pc = Pinecone(api_key=os.getenv("PIPECONE_KEY"))
    index = pc.Index("dense-index")
    index.delete(ids=["doc_"+str(doc_id)], namespace="example-namespace")
    return {"detail": "Deleted"}


@app.put("/ai_system_settings", response_model=AiSystemSettingsOut)
def update_ai_system_settings(
        settings_update: AiSystemSettingsUpdate,
        db: Session = Depends(get_db)
):
    system_settings = db.query(AiSystemSettings).first()
    if not system_settings:
        system_settings = AiSystemSettings(content=settings_update.content)
        db.add(system_settings)
    else:
        system_settings.content = settings_update.content
    db.commit()
    db.refresh(system_settings)
    return system_settings


@app.get("/ai_system_settings", response_model=AiSystemSettingsOut)
def read_documents(db: Session = Depends(get_db)):
    system_settings = db.query(AiSystemSettings).first()
    if not system_settings:
        system_settings = AiSystemSettings  (content='')
        db.add(system_settings)
        db.commit()
        db.refresh(system_settings)
    return system_settings


@app.get("/messages/{user_id}", response_model=List[MessagesOut])
def read_messages(user_id: str, db: Session = Depends(get_db)):
    return db.query(Messages).filter(Messages.user == user_id).all()

@app.delete("/messages/{user_id}/{message_id}")
def delete_message(user_id: str, message_id: int, db: Session = Depends(get_db)):
    db_message = db.query(Messages).filter(Messages.id == message_id, Messages.user == user_id).first()
    if not db_message:
        raise HTTPException(status_code=404, detail="Message not found")
    db.delete(db_message)
    db.commit()
    return {"detail": "Deleted"}