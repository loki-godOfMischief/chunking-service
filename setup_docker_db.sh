#!/bin/bash

# Database Setup Script for Docker PostgreSQL with pgvector
# This script sets up the rag_db database and enables the pgvector extension

set -e

echo "🐳 Setting up database in Docker PostgreSQL container..."
echo ""

# Try to find PostgreSQL container automatically
CONTAINER_NAME=$(docker ps --format "{{.Names}}" | grep -iE "(postgres|pgvector)" | head -1)

# Fallback to default name if not found
if [ -z "$CONTAINER_NAME" ]; then
    CONTAINER_NAME="postgres-pgvector"
fi

# Check if Docker container is running
if ! docker ps --format "{{.Names}}" | grep -qE "(postgres|pgvector)"; then
    echo "⚠️  No PostgreSQL container found!"
    echo ""
    echo "Please start it first with one of these options:"
    echo ""
    echo "Option 1: Using docker-compose (recommended):"
    echo "  docker-compose up -d"
    echo ""
    echo "Option 2: Using docker run:"
    echo "  docker run -d --name postgres-pgvector -p 5432:5432 -e POSTGRES_PASSWORD=postgres pgvector/pgvector:pg16"
    echo ""
    exit 1
fi

echo "✅ Found container: '$CONTAINER_NAME'"
echo ""

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 3

# Create database
echo "📦 Creating database 'rag_db'..."
docker exec -i "$CONTAINER_NAME" psql -U postgres -c "CREATE DATABASE rag_db;" 2>/dev/null || echo "   Database may already exist (that's okay)"

# Enable pgvector extension
echo "🔌 Enabling pgvector extension..."
docker exec -i "$CONTAINER_NAME" psql -U postgres -d rag_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Verify installation
echo "✅ Verifying pgvector installation..."
docker exec -i "$CONTAINER_NAME" psql -U postgres -d rag_db -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"

echo ""
echo "🎉 Database setup complete!"
echo ""
echo "Connection details:"
echo "  Host: localhost"
echo "  Port: 5432"
echo "  Database: rag_db"
echo "  User: postgres"
echo "  Password: postgres"
echo ""
echo "Connection string:"
echo "  postgresql://postgres:postgres@localhost:5432/rag_db"
echo ""
echo "The FastAPI app will automatically create the required tables on startup."
