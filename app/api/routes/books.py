"""Book-related API routes."""
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlmodel import Session, select
from app.models.database import Book, Topic, get_db
from app.services.ingestion import IngestionService
from pydantic import BaseModel
import tempfile
import os


router = APIRouter(prefix="/books", tags=["books"])


class TopicResponse(BaseModel):
    """Response model for topic."""
    id: int
    book_id: int
    topic_name: str
    start_page: int
    end_page: int
    
    class Config:
        from_attributes = True


class BookResponse(BaseModel):
    """Response model for book."""
    id: int
    title: str
    author: str | None
    upload_date: str
    
    class Config:
        from_attributes = True


@router.post("/upload", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def upload_book(
    file: UploadFile = File(...),
    title: str = None,
    author: str = None,
    db: Session = Depends(get_db)
):
    """
    Upload a PDF book and process it through the ingestion pipeline.
    
    Args:
        file: PDF file to upload
        title: Book title (optional, will use filename if not provided)
        author: Book author (optional)
        db: Database session
    
    Returns:
        Created book object
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported"
        )
    
    # Use filename as title if not provided
    if title is None:
        title = os.path.splitext(file.filename)[0]
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        try:
            # Write uploaded content to temp file
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
            
            # Process PDF through ingestion pipeline
            ingestion_service = IngestionService()
            book = ingestion_service.ingest_pdf(
                pdf_path=tmp_file_path,
                book_title=title,
                book_author=author,
                db_session=db
            )
            
            return BookResponse(
                id=book.id,
                title=book.title,
                author=book.author,
                upload_date=book.upload_date.isoformat()
            )
        finally:
            # Clean up temp file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)


@router.get("/{book_id}/topics", response_model=List[TopicResponse])
async def get_book_topics(
    book_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all topics for a specific book.
    
    Args:
        book_id: ID of the book
        db: Database session
    
    Returns:
        List of topics for the book
    """
    # Verify book exists
    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )
    
    # Get topics
    statement = select(Topic).where(Topic.book_id == book_id)
    topics = db.exec(statement).all()
    
    return [TopicResponse(
        id=topic.id,
        book_id=topic.book_id,
        topic_name=topic.topic_name,
        start_page=topic.start_page,
        end_page=topic.end_page
    ) for topic in topics]


@router.get("/", response_model=List[BookResponse])
async def list_books(db: Session = Depends(get_db)):
    """
    List all books.
    
    Args:
        db: Database session
    
    Returns:
        List of all books
    """
    statement = select(Book)
    books = db.exec(statement).all()
    
    return [BookResponse(
        id=book.id,
        title=book.title,
        author=book.author,
        upload_date=book.upload_date.isoformat()
    ) for book in books]
