#!/bin/bash

echo "Checking Docker PostgreSQL container..."
echo ""

# Find container
CONTAINER=$(docker ps --format "{{.Names}}" | grep -iE "(postgres|pgvector)" | head -1)

if [ -z "$CONTAINER" ]; then
    echo "❌ No PostgreSQL container found!"
    exit 1
fi

echo "✅ Found container: $CONTAINER"
echo ""

echo "Checking port mapping..."
docker ps --filter "name=$CONTAINER" --format "table {{.Names}}\t{{.Ports}}"
echo ""

echo "Testing connection to Docker container..."
docker exec -i "$CONTAINER" psql -U postgres -d rag_db -c "SELECT current_database(), version();" 2>&1 | head -5
