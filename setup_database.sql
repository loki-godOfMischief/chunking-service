-- ============================================
-- Database Setup Script for Edu-Tech RAG Backend
-- IMPORTANT: pgvector is a PostgreSQL EXTENSION, not a separate database type
-- You just need a regular PostgreSQL database, then enable the extension
-- ============================================

-- STEP 0: INSTALL pgvector FIRST (if you get "extension control file" error)
-- 
-- If you see: "ERROR: could not open extension control file"
-- You need to install pgvector on your PostgreSQL server first:
--
-- For macOS (Homebrew):
--   1. Open Terminal and run: brew install pgvector
--   2. Restart PostgreSQL: brew services restart postgresql
--
-- For Docker:
--   Use a PostgreSQL image with pgvector: pgvector/pgvector:pg16
--   Example: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres pgvector/pgvector:pg16
--
-- For other systems, see: https://github.com/pgvector/pgvector#installation
--
-- After installing, verify with: SELECT * FROM pg_available_extensions WHERE name = 'vector';

-- STEP 1: Create a regular PostgreSQL database
-- In DBeaver: Connect to your PostgreSQL server (usually the 'postgres' database)
-- Then run this command:
CREATE DATABASE rag_db;

-- STEP 2: Connect to the rag_db database in DBeaver
-- In DBeaver: Right-click on 'rag_db' -> SQL Editor -> New SQL Script
-- Then run the commands below:

-- Check if pgvector extension is available (should return a row if installed)
SELECT * FROM pg_available_extensions WHERE name = 'vector';

-- Enable pgvector extension (this adds vector capabilities to PostgreSQL)
-- This is what makes it a "pgvector database" - it's just PostgreSQL + the extension
-- If this fails, go back to STEP 0 and install pgvector first
CREATE EXTENSION IF NOT EXISTS vector;

-- Verify the extension is installed (you should see 'vector' in the results)
SELECT extname, extversion 
FROM pg_extension 
WHERE extname = 'vector';

-- ============================================
-- That's it! You now have a PostgreSQL database with pgvector enabled.
-- The application will automatically create these tables on startup:
-- - books (id, title, author, upload_date)
-- - topics (id, book_id, topic_name, start_page, end_page)
-- - vector_store (managed by pgvector/LlamaIndex)
-- ============================================

-- After starting the FastAPI app, verify tables are created:
-- SELECT table_name 
-- FROM information_schema.tables 
-- WHERE table_schema = 'public' 
-- ORDER BY table_name;
