#!/usr/bin/env python3
"""
Database Setup Script
Creates the database and enables pgvector extension.
"""
import sys
import os
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Get database URL from environment
database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/rag_db")

# Parse the URL to get connection details
# Format: postgresql://user:password@host:port/database
from urllib.parse import urlparse
parsed = urlparse(database_url)

# Create connection strings
base_url = f"postgresql://{parsed.username}:{parsed.password}@{parsed.hostname}:{parsed.port or 5432}"
admin_db_url = f"{base_url}/postgres"
target_db_url = f"{base_url}/rag_db"

print("=" * 60)
print("Database Setup for Edu-Tech RAG Backend")
print("=" * 60)
print()

try:
    # Step 1: Connect to postgres database and create rag_db
    print("Step 1: Creating database 'rag_db'...")
    admin_engine = create_engine(admin_db_url, isolation_level="AUTOCOMMIT")
    
    with admin_engine.connect() as conn:
        # Check if database exists
        result = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = 'rag_db'"))
        exists = result.fetchone()
        
        if exists:
            print("   ✓ Database 'rag_db' already exists")
        else:
            conn.execute(text("CREATE DATABASE rag_db"))
            print("   ✓ Database 'rag_db' created successfully")
    
    admin_engine.dispose()
    
    # Step 2: Connect to rag_db and enable pgvector extension
    print("\nStep 2: Enabling pgvector extension...")
    target_engine = create_engine(target_db_url)
    
    with target_engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
        print("   ✓ pgvector extension enabled")
        
        # Verify extension
        result = conn.execute(text("SELECT extname, extversion FROM pg_extension WHERE extname = 'vector'"))
        ext_info = result.fetchone()
        if ext_info:
            print(f"   ✓ pgvector version {ext_info[1]} installed")
    
    target_engine.dispose()
    
    print("\n" + "=" * 60)
    print("✅ Database setup completed successfully!")
    print("=" * 60)
    print("\nThe FastAPI application will automatically create the following tables on startup:")
    print("  - books")
    print("  - topics")
    print("  - vector_store (managed by pgvector)")
    print("\nYou can now start the FastAPI app with:")
    print("  uvicorn app.main:app --reload")
    
except OperationalError as e:
    print(f"\n❌ Error connecting to database: {e}")
    print("\nPlease check:")
    print("  1. PostgreSQL is running")
    print("  2. Connection details in .env file are correct")
    print("  3. User has permission to create databases")
    print("\nAlternatively, run the SQL commands manually in DBeaver:")
    print("  See setup_database.sql file")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    sys.exit(1)
