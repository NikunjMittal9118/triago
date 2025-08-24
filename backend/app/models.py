from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
import uuid

class Conversation(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    owner_user: Optional[str] = None
    assigned_model_id: Optional[str] = None
    router_version: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Message(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    convo_id: str
    role: str  # "user" or "assistant"
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PromptCache(SQLModel, table=True):
    prompt_hash: str = Field(primary_key=True)
    canonical_prompt: str
    assigned_model_id: str
    tags: Optional[str] = None
    complexity_score: Optional[int] = None
    tagging_version: Optional[str] = None
    router_version: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
