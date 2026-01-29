#!/bin/bash

# Quick database setup - finds your Docker container and sets up rag_db

echo "🔍 Finding PostgreSQL container..."
CONTAINER_NAME=$(docker ps --format "{{.Names}}" | grep -iE "(postgres|pgvector)" | head -1)

if [ -z "$CONTAINER_NAME" ]; then
    echo "❌ No PostgreSQL container found!"
    echo ""
    echo "Please make sure your Docker PostgreSQL container is running:"
    echo "  docker ps"
    exit 1
fi

echo "✅ Found container: $CONTAINER_NAME"
echo ""

echo "📦 Creating database 'rag_db'..."
docker exec -i "$CONTAINER_NAME" psql -U postgres -c "CREATE DATABASE rag_db;" 2>/dev/null || echo "   Database may already exist (that's okay)"
echo ""

echo "🔌 Enabling pgvector extension..."
docker exec -i "$CONTAINER_NAME" psql -U postgres -d rag_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
echo ""

echo "✅ Verifying setup..."
docker exec -i "$CONTAINER_NAME" psql -U postgres -d rag_db -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
echo ""

echo "🎉 Database setup complete!"
echo ""
echo "You can now run: python process_ncert_book.py"
