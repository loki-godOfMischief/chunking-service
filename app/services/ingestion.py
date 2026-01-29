"""Ingestion service for processing PDFs and creating vector embeddings."""
import os
from typing import List, Optional
from pathlib import Path
from llama_parse import LlamaParse
from llama_index.core.node_parser import HierarchicalNodeParser
from llama_index.core.schema import Document, BaseNode, NodeRelationship
from llama_index.core import Document as LlamaDocument
from app.config import settings
from app.services.toc_extraction import TOCExtractionService
from app.services.vector_store import VectorStoreService
from app.models.database import Book, Topic, Session


class IngestionService:
    """Service for ingesting PDFs and creating vector embeddings."""
    
    def __init__(self):
        """Initialize the ingestion service."""
        self.toc_service = TOCExtractionService()
        self.vector_store_service = VectorStoreService()
        
        # Initialize LlamaParse
        self.parser = LlamaParse(
            api_key=settings.llama_cloud_api_key or settings.openai_api_key,
            result_type="markdown",
            verbose=True,
        )
        
        # Initialize HierarchicalNodeParser with enhanced multi-level structure
        # Level 1: Large chunks (chapters) - 4096 chars
        # Level 2: Medium chunks (sections) - 2048 chars  
        # Level 3: Small chunks (subsections) - 512 chars
        # Overlap: 200 chars for better context preservation
        self.node_parser = HierarchicalNodeParser.from_defaults(
            chunk_sizes=[4096, 2048, 512],
            chunk_overlap=200
        )
    
    def parse_pdf(self, pdf_path: str) -> str:
        """
        Parse PDF using LlamaParse and return markdown.
        
        Args:
            pdf_path: Path to the PDF file
        
        Returns:
            Markdown string representation of the PDF
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Parse PDF to markdown
        documents = self.parser.load_data(pdf_path)
        
        # Combine all documents into single markdown text
        markdown_text = "\n\n".join([doc.text for doc in documents])
        
        return markdown_text
    
    def extract_toc_from_markdown(
        self,
        markdown_text: str,
        max_pages: int = 10
    ) -> List[dict]:
        """
        Extract Table of Contents from markdown.
        
        Args:
            markdown_text: Markdown text from PDF
            max_pages: Maximum pages to analyze for TOC
        
        Returns:
            List of topic dictionaries
        """
        return self.toc_service.extract_toc(markdown_text, max_pages)
    
    def _estimate_page_number(self, text_position: int, total_length: int, total_pages: int) -> int:
        """
        Estimate page number based on text position.
        
        Args:
            text_position: Character position in text
            total_length: Total length of text
            total_pages: Estimated total pages
        
        Returns:
            Estimated page number
        """
        if total_length == 0:
            return 1
        ratio = text_position / total_length
        estimated_page = max(1, int(ratio * total_pages) + 1)
        return estimated_page
    
    def _get_topic_for_page(
        self,
        page_number: int,
        topics: List[dict]
    ) -> Optional[str]:
        """
        Get topic name for a given page number.
        
        Args:
            page_number: Page number to look up
            topics: List of topic dictionaries with start_page and end_page
        
        Returns:
            Topic name if found, None otherwise
        """
        for topic in topics:
            if topic["start_page"] <= page_number <= topic["end_page"]:
                return topic["topic_name"]
        return None
    
    def create_hierarchical_nodes(
        self,
        markdown_text: str,
        book_id: int,
        topics: List[dict]
    ) -> List[BaseNode]:
        """
        Create hierarchical nodes with metadata tagging.
        
        Args:
            markdown_text: Full markdown text
            book_id: ID of the book
            topics: List of topics with page ranges
        
        Returns:
            List of nodes with metadata
        """
        # Create LlamaIndex Document
        document = LlamaDocument(text=markdown_text)
        
        # Parse into hierarchical nodes
        # This returns both parent and child nodes in a flat list
        nodes = self.node_parser.get_nodes_from_documents([document])
        
        # Estimate total pages (rough approximation: ~2000 chars per page)
        chars_per_page = 2000
        total_pages = max(1, len(markdown_text) // chars_per_page)
        
        # Tag each node with book_id and topic_name based on page number
        tagged_nodes = []
        for node in nodes:
            # Estimate page number from node's start position
            # Note: This is approximate. In production, you might want to
            # track actual page numbers during parsing
            start_char = node.start_char_idx if hasattr(node, 'start_char_idx') else 0
            estimated_page = self._estimate_page_number(
                start_char,
                len(markdown_text),
                total_pages
            )
            
            # Get topic for this page
            topic_name = self._get_topic_for_page(estimated_page, topics)
            
            # If no topic found, use "Introduction" or "Unknown"
            if topic_name is None:
                topic_name = "Introduction" if estimated_page <= 10 else "Unknown"
            
            # Add enhanced metadata to node
            node.metadata = node.metadata or {}
            node.metadata["book_id"] = str(book_id)
            node.metadata["topic_name"] = topic_name
            node.metadata["page_number"] = estimated_page
            
            # Determine node type based on size for better retrieval
            start_char = node.start_char_idx if hasattr(node, 'start_char_idx') else 0
            end_char = node.end_char_idx if hasattr(node, 'end_char_idx') else len(markdown_text)
            node_size = end_char - start_char
            
            if node_size >= 3000:
                node.metadata["node_type"] = "chapter"
            elif node_size >= 1500:
                node.metadata["node_type"] = "section"
            else:
                node.metadata["node_type"] = "chunk"
            
            tagged_nodes.append(node)
        
        return tagged_nodes
    
    def ingest_pdf(
        self,
        pdf_path: str,
        book_title: str,
        book_author: Optional[str] = None,
        db_session: Optional[Session] = None
    ) -> Book:
        """
        Complete ingestion pipeline: Parse PDF, extract TOC, create nodes, store.
        
        Args:
            pdf_path: Path to PDF file
            book_title: Title of the book
            book_author: Author of the book (optional)
            db_session: Database session
        
        Returns:
            Created Book object
        """
        if db_session is None:
            raise ValueError("Database session is required")
        
        # Step 1: Parse PDF to markdown
        print(f"Parsing PDF: {pdf_path}")
        markdown_text = self.parse_pdf(pdf_path)
        print(f"Parsed {len(markdown_text)} characters of markdown")
        
        # Step 2: Extract TOC
        print("Extracting Table of Contents...")
        topics_data = self.extract_toc_from_markdown(markdown_text)
        print(f"Extracted {len(topics_data)} topics")
        
        # Step 3: Create Book record
        book = Book(title=book_title, author=book_author)
        db_session.add(book)
        db_session.commit()
        db_session.refresh(book)
        print(f"Created book: {book.id} - {book.title}")
        
        # Step 4: Save Topics to database
        for topic_data in topics_data:
            topic = Topic(
                book_id=book.id,
                topic_name=topic_data["topic_name"],
                start_page=topic_data["start_page"],
                end_page=topic_data["end_page"]
            )
            db_session.add(topic)
        db_session.commit()
        print(f"Saved {len(topics_data)} topics to database")
        
        # Step 5: Create hierarchical nodes with metadata
        print("Creating hierarchical nodes...")
        nodes = self.create_hierarchical_nodes(markdown_text, book.id, topics_data)
        print(f"Created {len(nodes)} nodes")
        
        # Step 6: Upsert nodes into vector store
        print("Storing nodes in vector store...")
        self.vector_store_service.upsert_nodes(nodes)
        print("Nodes stored successfully")
        
        return book
