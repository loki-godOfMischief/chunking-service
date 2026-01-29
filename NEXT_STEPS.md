# Next Steps - Database Setup & Book Processing

## ✅ Step 1: Verify Docker Container is Running

The UUID you see (`9d5314090c16...`) is your Docker container ID. Let's verify it's running:

```bash
docker ps
```

You should see your PostgreSQL container listed. Note the container name (it might be `postgres-pgvector` or something else).

## ✅ Step 2: Set Up the Database

Run the database setup script:

```bash
cd /Users/bhupender.jaglan/Desktop/chunking-service
./setup_docker_db.sh
```

**OR manually run these commands:**

```bash
# Find your container name first
docker ps

# Replace 'postgres-pgvector' with your actual container name if different
CONTAINER_NAME="postgres-pgvector"  # or use the name from docker ps

# Create database
docker exec -i $CONTAINER_NAME psql -U postgres -c "CREATE DATABASE rag_db;" 2>/dev/null || echo "Database may already exist"

# Enable pgvector extension
docker exec -i $CONTAINER_NAME psql -U postgres -d rag_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Verify installation
docker exec -i $CONTAINER_NAME psql -U postgres -d rag_db -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
```

You should see output like:
```
 extname | extversion 
---------+------------
 vector  | 0.5.0
```

## ✅ Step 3: Verify Environment Variables

Make sure your `.env` file exists and has the correct configuration:

```bash
cd /Users/bhupender.jaglan/Desktop/chunking-service
cat .env
```

It should contain:
```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rag_db
OPENAI_API_KEY=sk-your-actual-key-here
```

If `.env` doesn't exist, create it:
```bash
cp .env.example .env
# Then edit .env and add your OpenAI API key
```

## ✅ Step 4: Process the NCERT Book

Now you can process the NCERT book using one of these methods:

### Option A: Using the Standalone Script (Recommended)

```bash
cd /Users/bhupender.jaglan/Desktop/chunking-service
python process_ncert_book.py
```

This will:
- Find the PDF at `~/Desktop/NCERT-Class-10-History.pdf`
- Parse it with LlamaParse
- Extract Table of Contents
- Create hierarchical chunks
- Store everything in the database

### Option B: Start FastAPI Server and Use API

**Terminal 1 - Start the server:**
```bash
cd /Users/bhupender.jaglan/Desktop/chunking-service
source venv/bin/activate  # If using virtual environment
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Upload the book:**
```bash
curl -X POST "http://localhost:8000/books/upload" \
  -F "file=@/Users/bhupender.jaglan/Desktop/NCERT-Class-10-History.pdf" \
  -F "title=NCERT Class 10 History" \
  -F "author=NCERT"
```

## ✅ Step 5: Verify Everything Works

**Check if book was created:**
```bash
# Using API (if server is running)
curl http://localhost:8000/books/

# Or using psql
docker exec -it postgres-pgvector psql -U postgres -d rag_db -c "SELECT id, title FROM books;"
```

**Check topics:**
```bash
curl http://localhost:8000/books/1/topics
```

**Check vector nodes:**
```bash
docker exec -it postgres-pgvector psql -U postgres -d rag_db -c "SELECT COUNT(*) FROM vector_store WHERE metadata->>'book_id' = '1';"
```

## ✅ Step 6: Test the Chat API

Once the book is processed, test the chat:

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "What were the main causes of nationalism in Europe?"
  }'
```

## Troubleshooting

### Container Name Issue

If the setup script can't find your container, find the name first:

```bash
docker ps
```

Then update the script or use the container name directly:

```bash
CONTAINER_NAME=$(docker ps --format "{{.Names}}" | grep -i postgres | head -1)
echo "Using container: $CONTAINER_NAME"
docker exec -i $CONTAINER_NAME psql -U postgres -d rag_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### Database Connection Error

If you get connection errors, verify:
1. Container is running: `docker ps`
2. Port 5432 is accessible: `docker ps` should show `0.0.0.0:5432->5432/tcp`
3. `.env` has correct `DATABASE_URL`

### pgvector Extension Error

If you see "extension control file" error:
- Make sure you're using the `pgvector/pgvector:pg16` image
- Check: `docker inspect <container-id> | grep Image`

## Quick Reference

**Container Management:**
```bash
# View running containers
docker ps

# View container logs
docker logs <container-id>

# Stop container
docker stop <container-id>

# Start container
docker start <container-id>
```

**Database Commands:**
```bash
# Connect to database
docker exec -it <container-name> psql -U postgres -d rag_db

# List databases
docker exec -it <container-name> psql -U postgres -l

# Check extensions
docker exec -it <container-name> psql -U postgres -d rag_db -c "\dx"
```

## What's Next?

After processing the book:
1. ✅ Explore topics: `GET /books/1/topics`
2. ✅ Chat with AI: `POST /chat/`
3. ✅ Use Swagger UI: http://localhost:8000/docs

For detailed guides:
- **Database Setup**: See `DOCKER_SETUP.md`
- **Hierarchical Chunking**: See `HIERARCHICAL_CHUNKING.md`
- **Quick Process**: See `QUICK_PROCESS.md`
