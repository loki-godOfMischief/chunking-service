#!/bin/bash

echo "Checking Docker PostgreSQL container..."
echo ""

# Check if container exists and is running
CONTAINER=$(docker ps -a --format "{{.Names}}" | grep -iE "(postgres|pgvector)" | head -1)

if [ -z "$CONTAINER" ]; then
    echo "❌ No PostgreSQL container found!"
    echo ""
    echo "Please start it with:"
    echo "  docker run -d --name postgres-pgvector -p 5433:5432 -e POSTGRES_PASSWORD=postgres pgvector/pgvector:pg16"
    exit 1
fi

echo "Container: $CONTAINER"
echo ""

# Check if running
if docker ps --format "{{.Names}}" | grep -q "$CONTAINER"; then
    echo "✅ Container is running"
else
    echo "⚠️  Container exists but is not running"
    echo "Starting container..."
    docker start "$CONTAINER"
    sleep 3
fi

echo ""
echo "Port mapping:"
docker ps --filter "name=$CONTAINER" --format "table {{.Names}}\t{{.Ports}}"
echo ""

echo "Testing connection..."
docker exec -i "$CONTAINER" psql -U postgres -c "SELECT version();" 2>&1 | head -3
