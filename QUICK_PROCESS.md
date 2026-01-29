# Quick Process Guide - NCERT Book

## Process the NCERT Class 10 History Book

### Prerequisites

1. ✅ Docker PostgreSQL with pgvector is running
2. ✅ Database is set up (`rag_db` exists with pgvector extension)
3. ✅ `.env` file is configured with OpenAI API key
4. ✅ PDF file exists on Desktop: `NCERT-Class-10-History.pdf`

### Quick Start

**Option 1: Run the standalone script**

```bash
cd /Users/bhupender.jaglan/Desktop/chunking-service
python process_ncert_book.py
```

**Option 2: Use the API endpoint**

```bash
curl -X POST "http://localhost:8000/books/upload" \
  -F "file=@/Users/bhupender.jaglan/Desktop/NCERT-Class-10-History.pdf" \
  -F "title=NCERT Class 10 History" \
  -F "author=NCERT"
```

### What Happens

1. **PDF Parsing** (~2-5 min)
   - Uses LlamaParse to convert PDF to markdown
   - Preserves structure, headings, and formatting

2. **TOC Extraction** (~30 sec)
   - Uses GPT-4o to extract Table of Contents
   - Identifies chapters and page ranges

3. **Hierarchical Chunking** (~1-2 min)
   - Creates 3-level hierarchy:
     - Chapters (4096 chars)
     - Sections (2048 chars)
     - Chunks (512 chars)

4. **Vector Storage** (~2-5 min)
   - Generates embeddings for all nodes
   - Stores in PostgreSQL with pgvector

### Expected Output

```
============================================================
📚 NCERT Class 10 History Book Processor
   Enhanced Hierarchical Chunking
============================================================

📄 Parsing PDF: /Users/.../NCERT-Class-10-History.pdf
   This may take a few minutes...
✅ Parsed 125000 characters of markdown
   Estimated pages: ~62

📑 Extracting Table of Contents...
✅ Extracted 8 topics/chapters
   1. The Rise of Nationalism in Europe (pages 1-15)
   2. Nationalism in India (pages 16-30)
   ... and 6 more

💾 Saving book to database...
✅ Created book: 1 - NCERT Class 10 History

💾 Saving topics to database...
✅ Saved 8 topics to database

🔨 Creating hierarchical nodes...
   Created 156 nodes
   📊 Node breakdown:
      - Chapter nodes: 12
      - Section nodes: 45
      - Chunk nodes: 99

💾 Storing nodes in vector store...
   This may take a few minutes for large books...
✅ Successfully stored 156 nodes in vector store

============================================================
🎉 Book processing complete!
============================================================
Book ID: 1
Title: NCERT Class 10 History
Topics: 8
Vector Nodes: 156
============================================================
```

### Verify Processing

**Check book in database:**

```bash
# Using psql
psql -U postgres -d rag_db -c "SELECT id, title FROM books;"

# Or using API
curl http://localhost:8000/books/
```

**Check topics:**

```bash
curl http://localhost:8000/books/1/topics
```

**Check vector nodes:**

```bash
psql -U postgres -d rag_db -c "SELECT COUNT(*) FROM vector_store WHERE metadata->>'book_id' = '1';"
```

### Troubleshooting

**Error: PDF not found**
- Ensure file is on Desktop: `~/Desktop/NCERT-Class-10-History.pdf`
- Or modify `pdf_path` in `process_ncert_book.py`

**Error: Database connection failed**
- Check Docker container is running: `docker ps | grep postgres`
- Verify `.env` has correct `DATABASE_URL`

**Error: OpenAI API key missing**
- Check `.env` file has `OPENAI_API_KEY=sk-...`
- Verify API key is valid

**Error: pgvector extension not found**
- Run: `./setup_docker_db.sh`
- Or manually: `docker exec postgres-pgvector psql -U postgres -d rag_db -c "CREATE EXTENSION vector;"`

### Next Steps

After processing:

1. **Test the chat API:**
   ```bash
   curl -X POST "http://localhost:8000/chat/" \
     -H "Content-Type: application/json" \
     -d '{
       "book_id": 1,
       "topic_name": "The Rise of Nationalism in Europe",
       "query": "What were the main causes of nationalism in Europe?"
     }'
   ```

2. **Use Swagger UI:**
   - Visit: http://localhost:8000/docs
   - Test endpoints interactively

3. **Query topics:**
   ```bash
   curl http://localhost:8000/books/1/topics
   ```

### Performance Tips

- **Faster processing**: Reduce chunk sizes in `process_ncert_book.py`
- **Better accuracy**: Increase TOC extraction pages (default: 15)
- **More context**: Increase chunk overlap (default: 200 chars)

### Support

For detailed information:
- **Hierarchical Chunking**: See `HIERARCHICAL_CHUNKING.md`
- **Database Setup**: See `DOCKER_SETUP.md`
- **API Usage**: See `QUICKSTART.md`
