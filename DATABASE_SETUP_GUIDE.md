# Database Setup Guide

## Understanding pgvector

**Important:** pgvector is NOT a separate database type. It's a **PostgreSQL extension** that adds vector search capabilities to a regular PostgreSQL database.

You just need:
1. A regular PostgreSQL database (any PostgreSQL database)
2. Enable the pgvector extension on that database

That's it! Once the extension is enabled, your PostgreSQL database can store and search vector embeddings.

## Step-by-Step Setup in DBeaver

### Step 1: Create a Regular PostgreSQL Database

1. In DBeaver, connect to your PostgreSQL server
2. Right-click on your PostgreSQL connection → **SQL Editor** → **New SQL Script**
3. Make sure you're connected to the `postgres` database (or any existing database)
4. Run this command:

```sql
CREATE DATABASE rag_db;
```

5. Refresh your database connections in DBeaver (right-click → Refresh)
6. You should now see `rag_db` in your database list

### Step 2: Enable pgvector Extension

1. In DBeaver, **connect to the `rag_db` database** (double-click it or right-click → Connect)
2. Right-click on `rag_db` → **SQL Editor** → **New SQL Script**
3. Run these commands:

```sql
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Verify it's installed (you should see 'vector' in the results)
SELECT extname, extversion 
FROM pg_extension 
WHERE extname = 'vector';
```

4. If you see a row with `extname = 'vector'`, you're all set! ✅

### Step 3: Verify Setup

Run this to see all extensions:

```sql
SELECT * FROM pg_extension;
```

You should see `vector` listed.

## Troubleshooting

### "extension 'vector' does not exist"

This means pgvector is not installed on your PostgreSQL server. You need to:

1. **Install pgvector on your PostgreSQL server:**
   - If using Homebrew on macOS: `brew install pgvector`
   - If using Docker: Use a PostgreSQL image with pgvector pre-installed
   - If using a cloud provider: Check if pgvector is available (most modern providers support it)

2. **Restart PostgreSQL** after installing

3. **Then try enabling the extension again**

### "permission denied to create extension"

You need superuser privileges. Either:
- Connect as a superuser (usually `postgres` user)
- Or ask your database administrator to enable it

## What Happens Next?

Once the database is set up and pgvector is enabled:

1. Start your FastAPI app: `uvicorn app.main:app --reload`
2. The app will automatically create these tables:
   - `books` - stores book metadata
   - `topics` - stores table of contents topics
   - `vector_store` - stores embeddings (managed by pgvector)

You don't need to create these tables manually - the app does it for you!

## Quick Reference

**Database Connection String (from .env):**
```
postgresql://postgres:postgres@localhost:5432/rag_db
```

**Required:**
- ✅ PostgreSQL database named `rag_db`
- ✅ pgvector extension enabled on that database

**Not Required:**
- ❌ Separate pgvector database type
- ❌ Manual table creation
- ❌ Special database configuration
