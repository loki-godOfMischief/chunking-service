#!/bin/bash

# Setup Docker PostgreSQL with pgvector on a unique port

set -e

PORT=5433
CONTAINER_NAME="postgres-pgvector"

echo "🐳 Setting up Docker PostgreSQL with pgvector..."
echo ""

# Remove old container if it exists
if docker ps -a --format "{{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
    echo "⚠️  Removing old container..."
    docker rm -f "$CONTAINER_NAME" 2>/dev/null || true
    echo "✅ Old container removed"
    echo ""
fi

# Start new container on port 5433
echo "🚀 Starting PostgreSQL container on port $PORT..."
docker run -d \
    --name "$CONTAINER_NAME" \
    -p "${PORT}:5432" \
    -e POSTGRES_USER=postgres \
    -e POSTGRES_PASSWORD=postgres \
    -e POSTGRES_DB=postgres \
    pgvector/pgvector:pg16

echo "✅ Container started"
echo ""

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 5

# Verify it's running
if docker ps --format "{{.Names}}" | grep -q "^${CONTAINER_NAME}$"; then
    echo "✅ Container is running"
    echo ""
    echo "Port mapping:"
    docker ps --filter "name=${CONTAINER_NAME}" --format "table {{.Names}}\t{{.Ports}}"
    echo ""
    
    # Test connection
    echo "Testing connection..."
    docker exec -i "$CONTAINER_NAME" psql -U postgres -c "SELECT version();" 2>&1 | head -3
    echo ""
    
    echo "🎉 Docker PostgreSQL is ready!"
    echo ""
    echo "Connection details:"
    echo "  Host: localhost"
    echo "  Port: $PORT"
    echo "  Database: rag_db (will be created)"
    echo "  User: postgres"
    echo "  Password: postgres"
    echo ""
    echo "Next steps:"
    echo "  1. Update .env: DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:${PORT}/rag_db"
    echo "  2. Run: python create_db_and_tables.py"
    echo "  3. Run: python process_ncert_book.py"
else
    echo "❌ Container failed to start"
    exit 1
fi
