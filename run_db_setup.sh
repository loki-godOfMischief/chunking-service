#!/bin/bash

# Database Setup Script
# This script attempts to create the database and enable pgvector
# If PostgreSQL is running locally with default settings

echo "Setting up database for Edu-Tech RAG Backend..."
echo ""

# Check if PostgreSQL is running
if ! pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo "⚠️  PostgreSQL doesn't appear to be running on localhost:5432"
    echo "Please run the SQL commands manually in DBeaver using setup_database.sql"
    exit 1
fi

echo "Creating database 'rag_db'..."
psql -U postgres -d postgres -c "CREATE DATABASE rag_db;" 2>/dev/null || echo "Database may already exist"

echo "Enabling pgvector extension..."
psql -U postgres -d rag_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

echo "Verifying pgvector installation..."
psql -U postgres -d rag_db -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"

echo ""
echo "✅ Database setup complete!"
echo "The FastAPI app will create the tables automatically on startup."
