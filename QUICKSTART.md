# Quick Start Guide

## Prerequisites Check

Before running, ensure you have:
- ✅ Python 3.9+ installed
- ✅ PostgreSQL installed and running
- ✅ OpenAI API key
- ✅ (Optional) LlamaCloud API key

## Step-by-Step Setup

### 1. Create Virtual Environment

```bash
cd /Users/bhupender.jaglan/Desktop/chunking-service
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

```bash
cp .env.example .env
```

Then edit `.env` file and add your credentials:

```bash
# Required: Your OpenAI API key
OPENAI_API_KEY=sk-your-actual-openai-key-here

# Database URL (adjust if needed)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rag_db

# Optional: LlamaCloud API key (uses OpenAI key if not provided)
LLAMA_CLOUD_API_KEY=your_llama_cloud_key_here
```

### 4. Set Up PostgreSQL Database

**Option A: Using Docker (Recommended - includes pgvector)**

```bash
# Start PostgreSQL with pgvector using docker-compose
docker-compose up -d

# Or using docker run directly:
# docker run -d --name postgres-pgvector -p 5432:5432 -e POSTGRES_PASSWORD=postgres pgvector/pgvector:pg16

# Set up the database and enable pgvector extension
./setup_docker_db.sh
```

**Option B: Local PostgreSQL Installation**

```bash
# Create database
createdb rag_db

# Enable pgvector extension (requires pgvector to be installed)
psql rag_db -c "CREATE EXTENSION vector;"
```

**Note:** If you get "extension control file" error, you need to install pgvector first:
- macOS: `brew install pgvector && brew services restart postgresql`
- Docker: Use the pgvector image (Option A above)

### 5. Run the Application

**Option A: Using the startup script**
```bash
./run.sh
```

**Option B: Manual start**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**

### 6. Verify It's Running

Open your browser and visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Root**: http://localhost:8000/

## Testing the API

### 1. Upload a PDF Book

```bash
curl -X POST "http://localhost:8000/books/upload" \
  -F "file=@/path/to/your/history_book.pdf" \
  -F "title=World History" \
  -F "author=John Doe"
```

**Response:** You'll get a book object with an `id`. Note this ID for next steps.

### 2. Get Topics (Table of Contents)

```bash
curl "http://localhost:8000/books/1/topics"
```

Replace `1` with your actual book ID.

### 3. Chat with AI (Restricted to a Topic)

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "Ancient Civilizations",
    "query": "What were the main achievements of ancient Egypt?"
  }'
```

Replace `book_id` and `topic_name` with actual values from step 2.

## Using the Interactive API Docs

The easiest way to test is using the Swagger UI:

1. Start the server
2. Visit: http://localhost:8000/docs
3. Click on any endpoint to expand it
4. Click "Try it out"
5. Fill in the parameters and click "Execute"

## Troubleshooting

### Database Connection Error
- **Docker users**: Ensure container is running: `docker ps | grep postgres-pgvector`
- **Local PostgreSQL**: Ensure PostgreSQL is running: `pg_isready`
- Check your `DATABASE_URL` in `.env`
- Verify database exists: `psql -l | grep rag_db` (or `docker exec postgres-pgvector psql -U postgres -l`)

### pgvector Extension Error
- **Docker**: Make sure you're using `pgvector/pgvector:pg16` image
- **Local**: Install pgvector: `brew install pgvector` (macOS) or see [pgvector installation guide](https://github.com/pgvector/pgvector#installation)
- Restart PostgreSQL after installing pgvector

### Import Errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

### Port Already in Use
- Change port: `uvicorn app.main:app --reload --port 8001`
- Or kill the process using port 8000

### OpenAI API Errors
- Verify your API key is correct in `.env`
- Check you have credits/quota available
- Ensure the key has access to `gpt-4o` model

## Next Steps

- Upload your first History book PDF
- Explore the extracted topics
- Start chatting with the AI about specific topics!
