from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
import uuid
from datetime import datetime

def uuid4() -> str:
    return str(uuid.uuid4())

class Industry(SQLModel, table=True):
    id: str = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(index=True, unique=True)
    is_active: bool = True

class Audience(SQLModel, table=True):
    id: str = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(index=True, unique=True)
    is_active: bool = True

class ClientProfile(SQLModel, table=True):
    id: str = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(index=True, unique=True)
    industry_id: Optional[str] = Field(default=None, foreign_key="industry.id")
    audience_id: Optional[str] = Field(default=None, foreign_key="audience.id")
    target_audience_desc: Optional[str] = None
    brand_voice: Optional[str] = None
    content_themes: Optional[str] = None  # CSV or JSON string
    competitors: Optional[str] = None     # CSV or JSON string
    keywords: Optional[str] = None        # CSV or JSON string

    industry: Optional[Industry] = Relationship()
    audience: Optional[Audience] = Relationship()

class GeneratedSession(SQLModel, table=True):
    """Stores a saved generation (history) for a client."""
    id: str = Field(default_factory=uuid4, primary_key=True)
    client_id: str = Field(foreign_key="clientprofile.id")
    campaign_theme: str
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    # JSON string of list[{"idea": str, "caption": str, "hashtags": {...}}]
    posts_json: str
