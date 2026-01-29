# Hierarchical Chunking Guide

This document explains the hierarchical chunking strategy used in this RAG system for processing educational books.

## Overview

Hierarchical chunking creates a multi-level structure of document chunks:
- **Level 1 (Chapters)**: Large chunks (~4096 chars) - High-level context
- **Level 2 (Sections)**: Medium chunks (~2048 chars) - Mid-level context  
- **Level 3 (Chunks)**: Small chunks (~512 chars) - Detailed content

This structure enables:
- ✅ Better context preservation across related content
- ✅ Improved retrieval accuracy with AutoMergingRetriever
- ✅ Topic-based filtering for focused queries
- ✅ Hierarchical relationships between chunks

## Architecture

### Chunking Strategy

```
Book PDF
  └── Parse to Markdown (LlamaParse)
      └── Extract TOC (GPT-4o)
          └── Hierarchical Node Parser
              ├── Chapter Nodes (4096 chars) - Parent nodes
              ├── Section Nodes (2048 chars) - Mid-level nodes
              └── Chunk Nodes (512 chars) - Child nodes
                  └── Store in Vector DB with metadata
```

### Node Types

1. **Chapter Nodes** (≥3000 chars)
   - Large parent nodes containing full chapter context
   - Used for high-level queries and context retrieval
   - Metadata: `node_type: "chapter"`

2. **Section Nodes** (1500-3000 chars)
   - Medium nodes containing section-level content
   - Bridge between chapters and detailed chunks
   - Metadata: `node_type: "section"`

3. **Chunk Nodes** (<1500 chars)
   - Small, focused nodes for precise retrieval
   - Used for specific fact extraction
   - Metadata: `node_type: "chunk"`

## Metadata Structure

Each node includes:

```python
{
    "book_id": "1",
    "topic_name": "The Rise of Nationalism in Europe",
    "page_number": 15,
    "chapter_level": 1,  # 1=chapter, 2=section, 3=subsection
    "node_type": "chapter",  # or "section" or "chunk"
    "node_index": 0,
    "char_start": 0,
    "char_end": 4096,
    "char_length": 4096,
    "text_preview": "In 1848, Frédéric Sorrieu..."
}
```

## Usage

### Processing a Book

**Option 1: Using the standalone script (for NCERT book)**

```bash
python process_ncert_book.py
```

**Option 2: Using the API**

```bash
curl -X POST "http://localhost:8000/books/upload" \
  -F "file=@NCERT-Class-10-History.pdf" \
  -F "title=NCERT Class 10 History" \
  -F "author=NCERT"
```

**Option 3: Using Python code**

```python
from app.services.ingestion import IngestionService
from app.models.database import get_db

db = next(get_db())
service = IngestionService()
book = service.ingest_pdf(
    pdf_path="path/to/book.pdf",
    book_title="Book Title",
    book_author="Author Name",
    db_session=db
)
```

## Retrieval Strategy

The system uses `AutoMergingRetriever` which:

1. **Retrieves child nodes** (small chunks) based on query similarity
2. **Automatically merges** with parent nodes (chapters/sections) for context
3. **Preserves hierarchy** by following parent-child relationships
4. **Filters by topic** to restrict search to relevant chapters

### Example Query Flow

```
User Query: "What were the causes of World War I?"
    ↓
1. Vector Search → Find relevant chunk nodes
    ↓
2. Auto-merge → Include parent section/chapter nodes
    ↓
3. Topic Filter → Only include nodes from "World War I" topic
    ↓
4. Return → Contextualized answer with full context
```

## Configuration

### Chunk Sizes

Current configuration in `app/services/ingestion.py`:

```python
HierarchicalNodeParser.from_defaults(
    chunk_sizes=[4096, 2048, 512],  # Three levels
    chunk_overlap=200  # Overlap for context
)
```

### Customization

To adjust chunk sizes, modify the `IngestionService.__init__` method:

```python
# For larger books (more context)
chunk_sizes=[6144, 3072, 1024]

# For smaller books (more granular)
chunk_sizes=[2048, 1024, 256]
```

## Benefits

### 1. Context Preservation
- Large chunks maintain full context
- Small chunks enable precise retrieval
- Overlap ensures continuity

### 2. Improved Retrieval
- AutoMergingRetriever combines best of both worlds
- Parent nodes provide context
- Child nodes provide precision

### 3. Topic-Based Filtering
- Filter by book and topic
- Restrict search to relevant chapters
- Reduce noise in results

### 4. Scalability
- Efficient storage with hierarchical relationships
- Fast retrieval with vector indexing
- Supports large books (100+ pages)

## Performance Considerations

### Processing Time
- **Small book** (<50 pages): ~2-5 minutes
- **Medium book** (50-100 pages): ~5-10 minutes
- **Large book** (>100 pages): ~10-20 minutes

### Storage
- **Average**: ~100-200 nodes per 100 pages
- **Storage**: ~1-2 MB per book (vectors + metadata)

### Retrieval Speed
- **Query time**: <500ms (with caching)
- **Top-K retrieval**: <200ms
- **Auto-merge**: +100-200ms

## Troubleshooting

### Issue: Too many small chunks
**Solution**: Increase minimum chunk size in `chunk_sizes`

### Issue: Missing context in answers
**Solution**: Ensure AutoMergingRetriever is enabled (`use_auto_merging=True`)

### Issue: Wrong topic filtering
**Solution**: Verify TOC extraction is accurate, check `topics` table

### Issue: Slow processing
**Solution**: Reduce chunk sizes or increase `chunk_overlap` for fewer nodes

## Best Practices

1. **TOC Quality**: Ensure accurate TOC extraction for better topic filtering
2. **Chunk Overlap**: Use 5-10% overlap (200-400 chars) for continuity
3. **Metadata**: Always include `book_id` and `topic_name` for filtering
4. **Testing**: Test retrieval with sample queries before production
5. **Monitoring**: Track node counts and retrieval performance

## References

- [LlamaIndex Hierarchical Chunking](https://docs.llamaindex.ai/en/stable/module_guides/loading/node_parsers/modules/hierarchical.html)
- [AutoMergingRetriever](https://docs.llamaindex.ai/en/stable/module_guides/deploying/query_engine/modules/auto_merging_retriever.html)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
