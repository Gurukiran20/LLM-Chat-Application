from pydantic import BaseModel
from typing import Literal

class ChatRequest(BaseModel):
    user_input: str

class ChatResponse(BaseModel):
    message: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserInDB(BaseModel):
    id: str
    email: str
    username: str
    hashed_password: str

class ChatMessage(BaseModel):
    user_id: str
    chat_id: str
    role: Literal['user', 'assistant']
    content: str
class UserCreate(BaseModel):
    username: str
    email: str
    password: str