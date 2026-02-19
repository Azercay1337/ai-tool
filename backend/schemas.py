from pydantic import BaseModel
from datetime import datetime

class AskMessage(BaseModel):
    content: str
    user: str

class DocumentCreate(BaseModel):
    content: str
    category: str
    tags: str

class DocumentUpdate(BaseModel):
    content: str
    category: str

class DocumentOut(BaseModel):
    id: int
    content: str
    category: str
    tags: str

    class Config:
        orm_mode = True


class AiSystemSettingsUpdate(BaseModel):
    content: str


class AiSystemSettingsOut(BaseModel):
    id: int
    content: str

    class Config:
        orm_mode = True


class MessagesOut(BaseModel):
    id: int
    content: str
    user: str
    answer: str
    datetime: datetime  # Add this field

    class Config:
        orm_mode = True
