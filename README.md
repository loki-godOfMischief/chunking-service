 # Edu-Tech RAG Backend

A high-scale Retrieval-Augmented Generation (RAG) backend system for educational content, built with FastAPI, LlamaIndex, and PostgreSQL with pgvector extension. This system enables intelligent document processing, hierarchical chunking, and topic-restricted AI conversations for educational materials.

## Table of Contents

- [Overview](#overview)
- [Architecture & Approach](#architecture--approach)
- [Features](#features)
- [Technical Specifications](#technical-specifications)
- [System Requirements](#system-requirements)
- [Installation & Setup](#installation--setup)
- [API Documentation](#api-documentation)
- [Usage Examples](#usage-examples)
- [Project Structure](#project-structure)
- [Database Schema](#database-schema)
- [Development](#development)
- [Troubleshooting](#troubleshooting)

---

## Overview

This RAG (Retrieval-Augmented Generation) system is designed specifically for educational content, particularly textbooks and academic materials. It provides:

### Quick Reference: Chunk Sizes

| Level | Size | Characters | Overlap | Use Case |
|-------|------|------------|---------|----------|
| **Chapter** | 4096 | ~4K | 200 | Full chapter context |
| **Section** | 2048 | ~2K | 200 | Section-level queries |
| **Chunk** | 512 | ~512 | 200 | Precise fact retrieval |

**Configuration**: `chunk_sizes=[4096, 2048, 512]`, `chunk_overlap=200`

- **Intelligent PDF Processing**: Extracts and processes PDF content with structure preservation
- **Automatic TOC Extraction**: Uses GPT-4o to identify chapters and topics
- **Hierarchical Chunking**: Multi-level document chunking for optimal context preservation
- **Topic-Restricted Chat**: AI conversations limited to specific book chapters/topics
- **Vector Search**: Semantic search using OpenAI embeddings stored in PostgreSQL with pgvector

---

## Architecture & Approach

### System Architecture

```
┌─────────────────┐
│   PDF Upload    │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│      PDF Processing Pipeline        │
│  ┌───────────────────────────────┐  │
│  │ 1. PDF Parsing (PyPDF/Llama)  │  │
│  │    → Extract text/markdown     │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ 2. TOC Extraction (GPT-4o)    │  │
│  │    → Identify chapters/topics │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ 3. Hierarchical Chunking      │  │
│  │    → Create multi-level nodes │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ 4. Embedding Generation       │  │
│  │    → OpenAI text-embedding-3  │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ 5. Vector Storage (pgvector)  │  │
│  │    → Store with metadata      │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│      Query & Retrieval Pipeline     │
│  ┌───────────────────────────────┐  │
│  │ User Query                    │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ Metadata Filtering            │  │
│  │ (book_id + topic_name)        │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ Vector Similarity Search      │  │
│  │ (pgvector cosine similarity)  │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ AutoMergingRetriever          │  │
│  │ (merge parent/child nodes)     │  │
│  └──────────────┬────────────────┘  │
│                 │                    │
│  ┌──────────────▼────────────────┐  │
│  │ GPT-4o Response Generation    │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

### Approach: Hierarchical Chunking Strategy

#### Multi-Level Document Structure

The system uses a **3-level hierarchical chunking** approach with the following chunk sizes:

| Level | Chunk Size | Characters | Purpose |
|-------|-----------|------------|---------|
| **Chapter Level** | 4096 | ~4K chars | Large parent nodes containing full chapter context |
| **Section Level** | 2048 | ~2K chars | Medium nodes containing section-level content |
| **Chunk Level** | 512 | ~512 chars | Small, focused nodes for precise retrieval |

**Detailed Breakdown:**

1. **Chapter Level** (4096 characters)
   - Large parent nodes containing full chapter context
   - Used for high-level queries and broad context retrieval
   - Preserves complete chapter narrative flow
   - Approximately 2-3 pages of content

2. **Section Level** (2048 characters)
   - Medium nodes containing section-level content
   - Bridge between chapters and detailed chunks
   - Maintains section coherence
   - Approximately 1 page of content

3. **Chunk Level** (512 characters)
   - Small, focused nodes for precise retrieval
   - Used for specific fact extraction
   - Enables granular search
   - Approximately 1/4 page of content

#### Chunk Overlap Strategy

- **Overlap Size**: **200 characters** between chunks
- **Purpose**: Ensures continuity and prevents information loss at boundaries
- **Benefit**: Related content spans multiple chunks, improving retrieval accuracy
- **Percentage**: ~5-10% overlap depending on chunk level

#### AutoMergingRetriever

The system uses LlamaIndex's `AutoMergingRetriever` which:

1. Retrieves relevant child nodes (small chunks) based on query similarity
2. Automatically merges with parent nodes (chapters/sections) for context
3. Preserves hierarchical relationships
4. Filters by topic to restrict search to relevant chapters

#### Topic-Based Filtering

- Each node is tagged with `book_id` and `topic_name` metadata
- Queries are automatically filtered to the specified topic
- Prevents information leakage between unrelated chapters
- Ensures focused, accurate responses

### Processing Pipeline

#### 1. PDF Parsing

**Primary Method**: PyPDF (fallback)
- Extracts text from PDF pages
- Preserves page structure
- Handles multi-column layouts

**Alternative Method**: LlamaParse (optional)
- Requires LlamaCloud API key
- Better structure preservation
- Handles complex layouts

#### 2. TOC Extraction

- Uses GPT-4o to analyze first 15 pages
- Extracts chapter names and page ranges
- Validates and structures TOC data
- Stores in `topics` table

#### 3. Node Creation & Tagging

- Creates hierarchical nodes using `HierarchicalNodeParser` with chunk sizes: **4096, 2048, 512**
- Chunk overlap: **200 characters**
- Tags each node with:
  - `book_id`: Links to book record
  - `topic_name`: Chapter/topic name
  - `page_number`: Estimated page location
  - `node_type`: chapter/section/chunk
  - `chapter_level`: Hierarchy level (1-3)

#### 4. Embedding Generation

- Uses OpenAI `text-embedding-3-small` model
- Batch processing for efficiency
- 1536-dimensional vectors
- Stored in PostgreSQL with pgvector

#### 5. Vector Storage

- PostgreSQL table: `vector_store`
- pgvector extension for similarity search
- Metadata filtering for topic restriction
- Efficient cosine similarity queries

---

## Features

### Core Features

- ✅ **PDF Ingestion**: Upload and process PDF books
- ✅ **Automatic TOC Extraction**: GPT-4o powered chapter identification
- ✅ **Hierarchical Chunking**: 3-level document structure
- ✅ **Topic-Based Filtering**: Restrict queries to specific chapters
- ✅ **Vector Search**: Semantic search with pgvector
- ✅ **AutoMergingRetriever**: Context-aware retrieval
- ✅ **RESTful API**: FastAPI-based endpoints
- ✅ **Docker Support**: Easy PostgreSQL setup with pgvector

### Advanced Features

- 🔄 **Fallback PDF Parser**: PyPDF when LlamaParse unavailable
- 📊 **Metadata Rich**: Comprehensive node tagging
- 🎯 **Precise Retrieval**: Multi-level chunking for accuracy
- ⚡ **Batch Processing**: Efficient embedding generation
- 🔍 **Similarity Filtering**: Configurable similarity thresholds

---

## Technical Specifications

### Technology Stack

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Framework** | FastAPI | 0.109.0 | Async web framework |
| **RAG Engine** | LlamaIndex | ≥0.10.5 | RAG orchestration |
| **PDF Parser** | PyPDF | ≥4.0.0 | PDF text extraction |
| **PDF Parser (Alt)** | LlamaParse | ≥0.4.0 | Advanced PDF parsing |
| **Database** | PostgreSQL | 12+ | Relational database |
| **Vector Extension** | pgvector | 0.2.4 | Vector similarity search |
| **Embedding Model** | OpenAI | text-embedding-3-small | Text embeddings (1536 dim) |
| **LLM** | OpenAI | gpt-4o | Text generation & TOC extraction |
| **ORM** | SQLModel | 0.0.16 | Database ORM |
| **Async DB** | asyncpg | ≥0.29.0 | Async PostgreSQL driver |

### Performance Specifications

#### Processing Performance

- **Small Book** (<50 pages): ~2-5 minutes
- **Medium Book** (50-100 pages): ~5-10 minutes
- **Large Book** (>100 pages): ~10-20 minutes

#### Storage Specifications

- **Average Nodes**: ~100-200 nodes per 100 pages
- **Storage per Book**: ~1-2 MB (vectors + metadata)
- **Embedding Dimension**: 1536 (text-embedding-3-small)

#### Query Performance

- **Query Time**: <500ms (with caching)
- **Top-K Retrieval**: <200ms
- **Auto-merge**: +100-200ms
- **Total Response**: <1 second

### Chunking Specifications

| Level | Chunk Size | Characters | Overlap | Purpose |
|-------|-----------|------------|---------|---------|
| **Chapter** | 4096 | ~4K chars | 200 chars | Full context, ~2-3 pages |
| **Section** | 2048 | ~2K chars | 200 chars | Mid-level context, ~1 page |
| **Chunk** | 512 | ~512 chars | 200 chars | Precise retrieval, ~1/4 page |

**Configuration**:
```python
chunk_sizes=[4096, 2048, 512]  # Three levels
chunk_overlap=200              # Overlap between chunks
```

**Rationale**:
- **4096 chars**: Captures full chapter context for comprehensive understanding
- **2048 chars**: Balances context and precision for section-level queries
- **512 chars**: Enables precise fact extraction and granular search
- **200 chars overlap**: Prevents information loss at chunk boundaries (~5-10% overlap)

### API Specifications

- **Base URL**: `http://localhost:8000`
- **API Documentation**: `/docs` (Swagger UI)
- **Health Check**: `/health`
- **Request Format**: JSON (multipart for file uploads)
- **Response Format**: JSON

---

## System Requirements

### Minimum Requirements

- **Python**: 3.9+
- **PostgreSQL**: 12+ with pgvector extension
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 1GB+ for database
- **Network**: Internet access for API calls

### Required API Keys

- **OpenAI API Key**: Required for embeddings and LLM
- **LlamaCloud API Key**: Optional (uses PyPDF fallback if not provided)

### Docker Requirements (Optional)

- **Docker**: 20.10+
- **Docker Compose**: 1.29+ (optional)

---

## Installation & Setup

### Quick Start

```bash
# 1. Clone and navigate
cd chunking-service

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 5. Set up database (Docker)
./setup_docker_fresh.sh
python create_db_and_tables.py

# 6. Run application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Detailed Setup

See:
- **[QUICKSTART.md](QUICKSTART.md)** - Step-by-step setup guide
- **[DOCKER_SETUP.md](DOCKER_SETUP.md)** - Docker-specific instructions
- **[DATABASE_SETUP_GUIDE.md](DATABASE_SETUP_GUIDE.md)** - Database configuration

### Environment Variables

Create `.env` file:

```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5433/rag_db

# OpenAI Configuration (Required)
OPENAI_API_KEY=sk-your-openai-key-here

# LlamaParse Configuration (Optional)
LLAMA_CLOUD_API_KEY=llx-your-llama-key-here

# Application Configuration
DEBUG=false
APP_NAME=Edu-Tech RAG Backend
APP_VERSION=1.0.0
```

---

## API Documentation

### Books Endpoints

#### Upload Book
```http
POST /books/upload
Content-Type: multipart/form-data

Parameters:
- file: PDF file (required)
- title: Book title (optional, uses filename if not provided)
- author: Book author (optional)
```

#### List Books
```http
GET /books/
```

#### Get Book Topics
```http
GET /books/{book_id}/topics
```

### Chat Endpoints

#### Chat with AI
```http
POST /chat/
Content-Type: application/json

Body:
{
  "book_id": 1,
  "topic_name": "The Rise of Nationalism in Europe",
  "query": "What were the main causes of nationalism?"
}
```

### Interactive API Docs

Visit `http://localhost:8000/docs` for Swagger UI with interactive testing.

---

## Usage Examples

### Step 1: Process NCERT Book (Standalone Script)

```bash
python process_ncert_book.py
```

This script:
1. Finds PDF at `~/Desktop/NCERT-Class-10-History.pdf`
2. Processes through full pipeline
3. Stores in database

### Step 2: Upload via API (Alternative)

```bash
curl -X POST "http://localhost:8000/books/upload" \
  -F "file=@/path/to/book.pdf" \
  -F "title=NCERT Class 10 History" \
  -F "author=NCERT"
```

### Step 3: Get Available Topics

```bash
# List all books
curl "http://localhost:8000/books/"

# Get topics for a specific book
curl "http://localhost:8000/books/1/topics"
```

**Response Example**:
```json
[
  {
    "id": 1,
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "start_page": 3,
    "end_page": 24
  },
  {
    "id": 2,
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "start_page": 49,
    "end_page": 76
  }
]
```

### Step 4: Chat with AI (Vector Embeddings)

The chat endpoint uses vector embeddings to answer questions **only from the book content**. Here are examples for the NCERT History book:

#### Example 1: Question about Nationalism in Europe

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "What were the main causes of the rise of nationalism in Europe during the 19th century?"
  }'
```

**Expected Response**:
```json
{
  "response": "Based on the book content, the main causes of nationalism in Europe...",
  "sources": [
    {
      "text": "The rise of nationalism in Europe was influenced by...",
      "score": 0.89,
      "metadata": {
        "book_id": "1",
        "topic_name": "The Rise of Nationalism in Europe",
        "page_number": 15
      }
    }
  ]
}
```

#### Example 2: Question about Nationalism in India

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "query": "What was the role of Mahatma Gandhi in the Indian independence movement?"
  }'
```

#### Example 3: Question about Global World

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Making of a Global World",
    "query": "How did the First World War impact the global economy?"
  }'
```

#### Example 4: Detailed Historical Event

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "Explain the significance of the French Revolution in spreading nationalist ideas across Europe."
  }'
```

#### Example 5: Compare Concepts

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Age of Industrialisation",
    "query": "What were the differences between the industrial revolution in Britain and other European countries?"
  }'
```

#### Example 6: Specific Dates/Events

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "query": "What happened during the Non-Cooperation Movement of 1920-1922?"
  }'
```

### Important Notes:

1. **Topic Restriction**: Answers come **ONLY** from the specified topic/chapter
2. **Book ID**: Use the book ID from `/books/` endpoint (usually `1` for first book)
3. **Topic Name**: Must match exactly as stored in database (check `/books/{id}/topics`)
4. **Response Format**: Includes answer and source citations with metadata
5. **No External Knowledge**: If information isn't in the book, the AI will say so

### Get Available Topics First

Before chatting, get the list of topics for your book:

```bash
# Get book ID
curl "http://localhost:8000/books/"

# Get topics for book ID 1
curl "http://localhost:8000/books/1/topics"
```

**Response**:
```json
[
  {
    "id": 1,
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "start_page": 3,
    "end_page": 24
  },
  {
    "id": 2,
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "start_page": 49,
    "end_page": 76
  }
]
```

Use the exact `topic_name` from this response in your chat queries.

**📚 For more chat examples, see [CHAT_EXAMPLES.md](CHAT_EXAMPLES.md)**

---

## Project Structure

```
chunking-service/
├── app/                          # Main application package
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   ├── config.py                 # Configuration management
│   ├── api/                      # API routes
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── books.py          # Book management endpoints
│   │       └── chat.py           # Chat endpoints
│   ├── models/                   # Data models
│   │   ├── __init__.py
│   │   └── database.py           # SQLModel models (Book, Topic)
│   └── services/                 # Business logic services
│       ├── __init__.py
│       ├── ingestion.py          # PDF ingestion pipeline
│       ├── toc_extraction.py     # TOC extraction using GPT-4o
│       └── vector_store.py       # Vector store operations
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
├── docker-compose.yml            # Docker Compose configuration
├── process_ncert_book.py         # Standalone book processing script
├── setup_docker_fresh.sh         # Docker setup script
├── create_db_and_tables.py       # Database initialization
├── README.md                     # This file
├── QUICKSTART.md                 # Quick start guide
├── DOCKER_SETUP.md               # Docker setup guide
├── HIERARCHICAL_CHUNKING.md      # Chunking strategy details
├── DATABASE_SETUP_GUIDE.md       # Database setup guide
└── CHAT_EXAMPLES.md              # Chat API examples with curl
```

---

## Database Schema

### Books Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key, auto-increment |
| `title` | VARCHAR | Book title (indexed) |
| `author` | VARCHAR | Book author (nullable) |
| `upload_date` | TIMESTAMP | Upload timestamp (auto) |

### Topics Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key, auto-increment |
| `book_id` | INTEGER | Foreign key to Books (indexed) |
| `topic_name` | VARCHAR | Topic/chapter name (indexed) |
| `start_page` | INTEGER | Starting page number |
| `end_page` | INTEGER | Ending page number |

### Vector Store Table (Managed by pgvector)

| Column | Type | Description |
|--------|------|-------------|
| `id` | UUID | Primary key |
| `embedding` | VECTOR(1536) | Embedding vector |
| `text` | TEXT | Node text content |
| `metadata` | JSONB | Node metadata (book_id, topic_name, etc.) |

**Metadata Structure**:
```json
{
  "book_id": "1",
  "topic_name": "The Rise of Nationalism in Europe",
  "page_number": 15,
  "chapter_level": 1,
  "node_type": "chapter",
  "node_index": 0,
  "char_start": 0,
  "char_end": 4096
}
```

---

## Development

### Running the Application

```bash
# Development mode (with auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Code Style

This project follows PEP 8 style guidelines. Recommended tools:

- `black` - Code formatting
- `flake8` - Linting
- `mypy` - Type checking

### Testing

```bash
# Run tests (when implemented)
pytest

# Run with coverage
pytest --cov=app
```

### Database Migrations

Tables are auto-created on startup via `init_db()`. For production, consider using Alembic for migrations.

---

## Troubleshooting

### Common Issues

#### Database Connection Error

**Problem**: `database "rag_db" does not exist`

**Solution**:
```bash
./setup_docker_fresh.sh
python create_db_and_tables.py
```

#### Port Already in Use

**Problem**: Port 5432 or 5433 already allocated

**Solution**: Use a different port in `.env`:
```bash
DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5434/rag_db
```

#### LlamaParse Authentication Error

**Problem**: `Not authenticated` error

**Solution**: 
- Get LlamaCloud API key from https://cloud.llamaindex.ai/
- Add to `.env`: `LLAMA_CLOUD_API_KEY=llx-your-key`
- Or use PyPDF fallback (automatic)

#### pgvector Extension Error

**Problem**: `extension control file not found`

**Solution**: Ensure using pgvector Docker image:
```bash
docker run -d --name postgres-pgvector -p 5433:5432 \
  -e POSTGRES_PASSWORD=postgres pgvector/pgvector:pg16
```

### Getting Help

- Check logs: Application logs show detailed error messages
- Database logs: `docker logs postgres-pgvector`
- API docs: Visit `/docs` for endpoint testing

---

## License

MIT License

---

## Acknowledgments

- **LlamaIndex** - RAG framework
- **pgvector** - Vector similarity search
- **FastAPI** - Modern web framework
- **OpenAI** - Embeddings and LLM

---

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

## Version History

- **v1.0.0** - Initial release
  - PDF ingestion with PyPDF/LlamaParse
  - Hierarchical chunking
  - Topic-based filtering
  - Vector search with pgvector
  - RESTful API
