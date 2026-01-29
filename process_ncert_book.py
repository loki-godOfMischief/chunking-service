#!/usr/bin/env python3
"""
Enhanced Hierarchical Chunking Script for NCERT Class 10 History Book
This script processes the PDF with improved hierarchical chunking for better RAG performance.
"""
import os
import sys
from pathlib import Path
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

from llama_parse import LlamaParse
from llama_index.core.node_parser import (
    HierarchicalNodeParser,
    SemanticSplitterNodeParser,
    MarkdownNodeParser
)
from llama_index.core.schema import Document as LlamaDocument, BaseNode
from llama_index.core import Document
from app.config import settings
from app.services.toc_extraction import TOCExtractionService
from app.services.vector_store import VectorStoreService
from app.models.database import Book, Topic, Session, get_db, init_db

# Alternative PDF parser
try:
    import pypdf
    HAS_PYPDF = True
except ImportError:
    try:
        import PyPDF2 as pypdf
        HAS_PYPDF = True
    except ImportError:
        HAS_PYPDF = False


class EnhancedHierarchicalChunker:
    """Enhanced hierarchical chunker with multi-level structure support."""
    
    def __init__(self, use_llamaparse: bool = True):
        """Initialize the chunker with multiple parsing strategies."""
        self.use_llamaparse = use_llamaparse
        self.parser = None
        
        if use_llamaparse:
            print("   Initializing LlamaParse...")
            # Initialize LlamaParse - requires LlamaCloud API key
            llama_api_key = settings.llama_cloud_api_key or settings.openai_api_key
            if not llama_api_key:
                print("   ⚠️  No API key found, will use alternative PDF parser")
                self.use_llamaparse = False
            else:
                try:
                    self.parser = LlamaParse(
                        api_key=llama_api_key,
                        result_type="markdown",
                        verbose=True,
                    )
                    print("   ✅ LlamaParse initialized")
                except Exception as e:
                    print(f"   ⚠️  LlamaParse initialization failed: {e}")
                    print("   Will use alternative PDF parser")
                    self.use_llamaparse = False
        
        if not self.use_llamaparse:
            if not HAS_PYPDF:
                raise ImportError(
                    "❌ No PDF parser available!\n\n"
                    "Please install pypdf:\n"
                    "  pip install pypdf\n\n"
                    "Or get a LlamaCloud API key for better PDF parsing."
                )
            print("   Using PyPDF for PDF extraction...")
        
        print("   Initializing TOC service...")
        
        # Initialize TOC extraction service
        self.toc_service = TOCExtractionService()
        
        # Initialize vector store service
        self.vector_store_service = VectorStoreService()
        
        # Multi-level hierarchical parser
        # Level 1: Large chunks (chapters) - 4096 chars
        # Level 2: Medium chunks (sections) - 2048 chars  
        # Level 3: Small chunks (subsections) - 512 chars
        self.hierarchical_parser = HierarchicalNodeParser.from_defaults(
            chunk_sizes=[4096, 2048, 512],
            chunk_overlap=200,  # Overlap between chunks for context
        )
        
        # Markdown parser for better structure preservation
        self.markdown_parser = MarkdownNodeParser()
    
    def parse_pdf_with_pypdf(self, pdf_path: str) -> str:
        """
        Parse PDF using PyPDF as fallback when LlamaParse is not available.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Text representation of the PDF
        """
        print("   Using PyPDF to extract text...")
        text_parts = []
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                print(f"   Found {total_pages} pages")
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        text = page.extract_text()
                        if text.strip():
                            # Add page marker for better structure
                            text_parts.append(f"\n\n--- Page {page_num} ---\n\n{text}")
                        if page_num % 10 == 0:
                            print(f"   Processed {page_num}/{total_pages} pages...")
                    except Exception as e:
                        print(f"   ⚠️  Warning: Could not extract text from page {page_num}: {e}")
                        continue
                
                markdown_text = "\n".join(text_parts)
                print(f"✅ Extracted {len(markdown_text)} characters from PDF")
                return markdown_text
                
        except Exception as e:
            raise ValueError(f"Failed to parse PDF with PyPDF: {e}")
    
    def parse_pdf(self, pdf_path: str) -> str:
        """
        Parse PDF using LlamaParse (preferred) or PyPDF (fallback).
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Markdown/text representation of the PDF
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        print(f"📄 Parsing PDF: {pdf_path}")
        print("   This may take a few minutes...")
        
        # Try LlamaParse first if available
        if self.use_llamaparse and self.parser:
            try:
                print("   Attempting to use LlamaParse...")
                documents = self.parser.load_data(pdf_path)
                markdown_text = "\n\n".join([doc.text for doc in documents])
                
                if len(markdown_text) > 0:
                    print(f"✅ Parsed {len(markdown_text)} characters with LlamaParse")
                    print(f"   Estimated pages: ~{len(markdown_text) // 2000}")
                    return markdown_text
                else:
                    print("   ⚠️  LlamaParse returned empty content, falling back to PyPDF...")
            except Exception as e:
                error_msg = str(e).lower()
                if "not authenticated" in error_msg or "authentication" in error_msg:
                    print("   ⚠️  LlamaParse authentication failed, falling back to PyPDF...")
                    print("   (Using OpenAI key for TOC extraction and embeddings instead)")
                else:
                    print(f"   ⚠️  LlamaParse error: {e}")
                    print("   Falling back to PyPDF...")
        
        # Fallback to PyPDF
        if not HAS_PYPDF:
            raise ImportError(
                "❌ No PDF parser available!\n\n"
                "Please install pypdf:\n"
                "  pip install pypdf\n\n"
                "Or get a LlamaCloud API key for better PDF parsing."
            )
        
        markdown_text = self.parse_pdf_with_pypdf(pdf_path)
        print(f"   Estimated pages: ~{len(markdown_text) // 2000}")
        return markdown_text
    
    def extract_structure(self, markdown_text: str) -> Dict:
        """
        Extract book structure (TOC, chapters, sections).
        
        Args:
            markdown_text: Full markdown text
            
        Returns:
            Dictionary with structure information
        """
        print("\n📑 Extracting Table of Contents...")
        
        # Extract TOC (analyze more pages for NCERT books)
        topics_data = self.toc_service.extract_toc(markdown_text, max_pages=15)
        
        print(f"✅ Extracted {len(topics_data)} topics/chapters")
        for i, topic in enumerate(topics_data[:5], 1):  # Show first 5
            print(f"   {i}. {topic['topic_name']} (pages {topic['start_page']}-{topic['end_page']})")
        if len(topics_data) > 5:
            print(f"   ... and {len(topics_data) - 5} more")
        
        return {
            "topics": topics_data,
            "total_pages": max([t["end_page"] for t in topics_data] + [1])
        }
    
    def _estimate_page_number(
        self, 
        text_position: int, 
        total_length: int, 
        total_pages: int
    ) -> int:
        """Estimate page number based on text position."""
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
        """Get topic name for a given page number."""
        for topic in topics:
            if topic["start_page"] <= page_number <= topic["end_page"]:
                return topic["topic_name"]
        return None
    
    def _get_chapter_level(self, topic_name: str) -> int:
        """
        Determine chapter level based on topic name patterns.
        Returns: 1 for main chapters, 2 for sections, 3 for subsections
        """
        # Simple heuristic: check for numbering patterns
        if any(keyword in topic_name.lower() for keyword in ['chapter', 'unit']):
            return 1  # Main chapter
        elif any(keyword in topic_name.lower() for keyword in ['section', 'part']):
            return 2  # Section
        else:
            return 3  # Subsection
    
    def create_enhanced_hierarchical_nodes(
        self,
        markdown_text: str,
        book_id: int,
        topics: List[dict],
        total_pages: int
    ) -> List[BaseNode]:
        """
        Create enhanced hierarchical nodes with rich metadata.
        
        Args:
            markdown_text: Full markdown text
            book_id: ID of the book
            topics: List of topics with page ranges
            total_pages: Total number of pages
            
        Returns:
            List of nodes with enhanced metadata
        """
        print("\n🔨 Creating hierarchical nodes...")
        
        # First, parse markdown to preserve structure
        markdown_doc = LlamaDocument(text=markdown_text)
        
        # Create hierarchical nodes
        nodes = self.hierarchical_parser.get_nodes_from_documents([markdown_doc])
        
        print(f"   Created {len(nodes)} nodes")
        
        # Tag nodes with enhanced metadata
        tagged_nodes = []
        for idx, node in enumerate(nodes):
            # Estimate page number
            start_char = node.start_char_idx if hasattr(node, 'start_char_idx') else 0
            end_char = node.end_char_idx if hasattr(node, 'end_char_idx') else len(markdown_text)
            estimated_page = self._estimate_page_number(
                start_char,
                len(markdown_text),
                total_pages
            )
            
            # Get topic for this page
            topic_name = self._get_topic_for_page(estimated_page, topics)
            
            # Determine hierarchy level
            if topic_name:
                chapter_level = self._get_chapter_level(topic_name)
            else:
                chapter_level = 3  # Default to subsection level
                topic_name = "Introduction" if estimated_page <= 10 else "Unknown"
            
            # Determine node type based on size
            node_size = end_char - start_char
            if node_size >= 3000:
                node_type = "chapter"  # Large parent node
            elif node_size >= 1500:
                node_type = "section"  # Medium parent node
            else:
                node_type = "chunk"  # Small child node
            
            # Enhanced metadata
            node.metadata = node.metadata or {}
            node.metadata.update({
                "book_id": str(book_id),
                "topic_name": topic_name,
                "page_number": estimated_page,
                "chapter_level": chapter_level,
                "node_type": node_type,
                "node_index": idx,
                "char_start": start_char,
                "char_end": end_char,
                "char_length": node_size,
            })
            
            # Add node text preview for debugging
            node_text_preview = node.text[:100].replace('\n', ' ')
            node.metadata["text_preview"] = node_text_preview + "..." if len(node.text) > 100 else node_text_preview
            
            tagged_nodes.append(node)
        
        # Print statistics
        chapter_nodes = [n for n in tagged_nodes if n.metadata.get("node_type") == "chapter"]
        section_nodes = [n for n in tagged_nodes if n.metadata.get("node_type") == "section"]
        chunk_nodes = [n for n in tagged_nodes if n.metadata.get("node_type") == "chunk"]
        
        print(f"   📊 Node breakdown:")
        print(f"      - Chapter nodes: {len(chapter_nodes)}")
        print(f"      - Section nodes: {len(section_nodes)}")
        print(f"      - Chunk nodes: {len(chunk_nodes)}")
        
        return tagged_nodes
    
    def process_book(
        self,
        pdf_path: str,
        book_title: str,
        book_author: Optional[str] = None
    ) -> Book:
        """
        Complete processing pipeline for a book.
        
        Args:
            pdf_path: Path to PDF file
            book_title: Title of the book
            book_author: Author of the book (optional)
            
        Returns:
            Created Book object
        """
        # Initialize database tables if they don't exist
        print("\n🔧 Ensuring database tables exist...")
        try:
            init_db()
            print("✅ Database tables ready")
        except Exception as e:
            print(f"⚠️  Warning: Could not initialize tables (they may already exist): {e}")
        
        # Get database session
        db = next(get_db())
        
        try:
            # Step 1: Parse PDF
            markdown_text = self.parse_pdf(pdf_path)
            
            # Step 2: Extract structure
            structure = self.extract_structure(markdown_text)
            topics_data = structure["topics"]
            total_pages = structure["total_pages"]
            
            # Step 3: Create Book record
            print("\n💾 Saving book to database...")
            book = Book(title=book_title, author=book_author)
            db.add(book)
            db.commit()
            db.refresh(book)
            print(f"✅ Created book: {book.id} - {book.title}")
            
            # Step 4: Save Topics to database
            print("\n💾 Saving topics to database...")
            for topic_data in topics_data:
                topic = Topic(
                    book_id=book.id,
                    topic_name=topic_data["topic_name"],
                    start_page=topic_data["start_page"],
                    end_page=topic_data["end_page"]
                )
                db.add(topic)
            db.commit()
            print(f"✅ Saved {len(topics_data)} topics to database")
            
            # Step 5: Create hierarchical nodes
            nodes = self.create_enhanced_hierarchical_nodes(
                markdown_text,
                book.id,
                topics_data,
                total_pages
            )
            
            # Step 6: Store nodes in vector store
            print("\n💾 Storing nodes in vector store...")
            print("   This may take a few minutes for large books...")
            self.vector_store_service.upsert_nodes(nodes)
            print(f"✅ Successfully stored {len(nodes)} nodes in vector store")
            
            print("\n" + "="*60)
            print("🎉 Book processing complete!")
            print("="*60)
            print(f"Book ID: {book.id}")
            print(f"Title: {book.title}")
            print(f"Topics: {len(topics_data)}")
            print(f"Vector Nodes: {len(nodes)}")
            print("="*60)
            
            return book
            
        except Exception as e:
            db.rollback()
            print(f"\n❌ Error processing book: {e}")
            raise
        finally:
            db.close()


def main():
    """Main function to process the NCERT book."""
    try:
        # Path to the NCERT book on desktop
        desktop_path = Path.home() / "Desktop"
        pdf_path = desktop_path / "NCERT-Class-10-History.pdf"
        
        print("="*60)
        print("📚 NCERT Class 10 History Book Processor")
        print("   Enhanced Hierarchical Chunking")
        print("="*60)
        print()
        
        if not pdf_path.exists():
            print(f"❌ PDF not found at: {pdf_path}")
            print("   Please ensure the file exists on your Desktop")
            return 1
        
        print(f"✅ Found PDF: {pdf_path}")
        print(f"   File size: {pdf_path.stat().st_size / 1024 / 1024:.2f} MB")
        print()
        
        # Initialize chunker
        print("🔧 Initializing chunker...")
        chunker = EnhancedHierarchicalChunker()
        print("✅ Chunker initialized")
        print()
        
        # Process the book
        book = chunker.process_book(
            pdf_path=str(pdf_path),
            book_title="NCERT Class 10 History",
            book_author="NCERT"
        )
        
        print(f"\n✅ Successfully processed book: {book.title}")
        print(f"   You can now query the book using the API or chat interface")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Failed to process book: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
