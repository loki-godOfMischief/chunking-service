# Docker Setup Guide

This guide helps you set up PostgreSQL with pgvector using Docker.

## Quick Start

### 1. Start PostgreSQL Container

**Option A: Using docker-compose (Recommended)**

```bash
docker-compose up -d
```

**Option B: Using docker run**

```bash
docker run -d \
  --name postgres-pgvector \
  -p 5432:5432 \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=postgres \
  pgvector/pgvector:pg16
```

### 2. Set Up Database

Run the setup script:

```bash
./setup_docker_db.sh
```

This script will:
- ✅ Check if the container is running
- ✅ Create the `rag_db` database
- ✅ Enable the pgvector extension
- ✅ Verify the installation

### 3. Verify Setup

Connect to the database and verify pgvector is enabled:

```bash
docker exec -it postgres-pgvector psql -U postgres -d rag_db -c "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
```

You should see output like:
```
 extname | extversion 
---------+------------
 vector  | 0.5.0
```

## Using DBeaver or Other Database Tools

**Connection Details:**
- **Host:** `localhost`
- **Port:** `5432`
- **Database:** `rag_db`
- **Username:** `postgres`
- **Password:** `postgres`

**Connection String:**
```
postgresql://postgres:postgres@localhost:5432/rag_db
```

## Manual Setup (Alternative)

If you prefer to set up manually:

```bash
# Connect to PostgreSQL container
docker exec -it postgres-pgvector psql -U postgres

# Create database
CREATE DATABASE rag_db;

# Connect to the new database
\c rag_db

# Enable pgvector extension
CREATE EXTENSION vector;

# Verify
SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';

# Exit
\q
```

## Managing the Container

### Start Container
```bash
docker-compose start
# or
docker start postgres-pgvector
```

### Stop Container
```bash
docker-compose stop
# or
docker stop postgres-pgvector
```

### View Logs
```bash
docker-compose logs -f
# or
docker logs -f postgres-pgvector
```

### Remove Container (⚠️ This deletes all data)
```bash
docker-compose down -v
# or
docker stop postgres-pgvector && docker rm postgres-pgvector
```

## Troubleshooting

### Container Not Running
```bash
# Check if container exists
docker ps -a | grep postgres-pgvector

# Start it if stopped
docker start postgres-pgvector

# Or recreate it
docker-compose up -d
```

### Port Already in Use
If port 5432 is already in use, you can change it in `docker-compose.yml`:

```yaml
ports:
  - "5433:5432"  # Use 5433 instead of 5432
```

Then update your `.env` file:
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/rag_db
```

### Extension Not Found
Make sure you're using the correct image: `pgvector/pgvector:pg16`

Check available extensions:
```bash
docker exec postgres-pgvector psql -U postgres -d rag_db -c "SELECT * FROM pg_available_extensions WHERE name = 'vector';"
```

### Permission Denied
Make sure you're connecting as the `postgres` user (superuser). The default password is `postgres`.

## Data Persistence

Data is stored in a Docker volume named `postgres_data`. This means:
- ✅ Data persists even if you stop/restart the container
- ✅ Data persists even if you remove and recreate the container (unless you use `-v` flag)
- ⚠️ Data is lost if you remove the volume: `docker volume rm chunking-service_postgres_data`

## Next Steps

Once the database is set up:
1. Update your `.env` file with the connection string
2. Start your FastAPI application: `./run.sh`
3. The app will automatically create the required tables
