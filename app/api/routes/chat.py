"""Chat API routes for RAG queries."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from app.models.database import Book, Topic, get_db
from app.services.vector_store import VectorStoreService
from llama_index.llms.openai import OpenAI
from llama_index.core import PromptTemplate
from app.config import settings
from pydantic import BaseModel


router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    book_id: int
    topic_name: str
    query: str


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str
    sources: list[dict] | None = None


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Chat with AI restricted to a specific book and topic.
    
    Args:
        request: Chat request with book_id, topic_name, and query
        db: Database session
    
    Returns:
        AI response with sources
    """
    # Verify book exists
    book = db.get(Book, request.book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {request.book_id} not found"
        )
    
    # Verify topic exists for this book
    statement = select(Topic).where(
        Topic.book_id == request.book_id,
        Topic.topic_name == request.topic_name
    )
    topic = db.exec(statement).first()
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topic '{request.topic_name}' not found for book {request.book_id}"
        )
    
    # Initialize LLM
    llm = OpenAI(
        model="gpt-4o",
        api_key=settings.openai_api_key,
        temperature=0.7
    )
    
    # Create query engine with metadata filters
    vector_store_service = VectorStoreService()
    query_engine = vector_store_service.create_query_engine(
        book_id=request.book_id,
        topic_name=request.topic_name,
        llm=llm,
        similarity_top_k=5,
        similarity_cutoff=0.7
    )
    
    # Create custom prompt template
    prompt_template = PromptTemplate(
        """You are a helpful assistant answering questions about a History book.
        You can ONLY use information from the provided context, which is restricted
        to the topic: {topic_name} from the book: {book_title}.
        
        If the question cannot be answered from the provided context, please say so.
        
        Context information:
        {context_str}
        
        Question: {query_str}
        
        Answer: """
    )
    
    # Update the query engine's prompt template
    query_engine.update_prompts({
        "response_synthesizer:text_qa_template": prompt_template.partial_format(
            topic_name=request.topic_name,
            book_title=book.title
        )
    })
    
    # Query
    response = query_engine.query(request.query)
    
    # Extract sources
    sources = []
    if hasattr(response, 'source_nodes'):
        for node in response.source_nodes:
            sources.append({
                "text": node.text[:200] + "..." if len(node.text) > 200 else node.text,
                "score": node.score if hasattr(node, 'score') else None,
                "metadata": node.metadata if hasattr(node, 'metadata') else {}
            })
    
    return ChatResponse(
        response=str(response),
        sources=sources
    )
