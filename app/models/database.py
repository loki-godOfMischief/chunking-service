"""Database models and connection setup."""
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, create_engine, Session
from app.config import settings


class Book(SQLModel, table=True):
    """Book model representing uploaded PDFs."""
    __tablename__ = "books"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    author: Optional[str] = None
    upload_date: datetime = Field(default_factory=datetime.utcnow)


class Topic(SQLModel, table=True):
    """Topic model representing chapters/sections from book TOC."""
    __tablename__ = "topics"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    book_id: int = Field(foreign_key="books.id", index=True)
    topic_name: str = Field(index=True)
    start_page: int
    end_page: int


# Database engine
engine = create_engine(settings.database_url, echo=settings.debug)


def init_db():
    """Initialize database tables and pgvector extension."""
    # Create all tables
    SQLModel.metadata.create_all(engine)
    
    # Enable pgvector extension
    with Session(engine) as session:
        from sqlalchemy import text
        session.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        session.commit()


def get_db():
    """Dependency for getting database session."""
    with Session(engine) as session:
        yield session
