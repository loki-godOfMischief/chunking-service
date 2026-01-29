#!/usr/bin/env python3
"""Create database and tables if they don't exist."""
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from psycopg2 import connect, sql

sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings

# Parse connection string
# postgresql://postgres:postgres@127.0.0.1:5432/rag_db
db_url = settings.database_url
parts = db_url.replace("postgresql://", "").split("@")
auth = parts[0].split(":")
host_port = parts[1].split("/")
db_name = host_port[1]
host_port_parts = host_port[0].split(":")
host = host_port_parts[0]
port = int(host_port_parts[1]) if len(host_port_parts) > 1 else 5432
user = auth[0]
password = auth[1] if len(auth) > 1 else ""

print(f"Connecting to PostgreSQL server...")
print(f"  Host: {host}")
print(f"  Port: {port}")
print(f"  User: {user}")
print(f"  Database: {db_name}")
print("")

# Step 1: Connect to postgres database to create rag_db
try:
    print("Step 1: Connecting to 'postgres' database...")
    admin_conn = connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database="postgres"
    )
    admin_conn.autocommit = True
    admin_cursor = admin_conn.cursor()
    
    # Check if database exists
    admin_cursor.execute(
        "SELECT 1 FROM pg_database WHERE datname = %s",
        (db_name,)
    )
    exists = admin_cursor.fetchone()
    
    if exists:
        print(f"   ✓ Database '{db_name}' already exists")
    else:
        print(f"   Creating database '{db_name}'...")
        admin_cursor.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name))
        )
        print(f"   ✓ Database '{db_name}' created")
    
    admin_cursor.close()
    admin_conn.close()
    
    # Step 2: Connect to rag_db and enable pgvector
    print(f"\nStep 2: Connecting to '{db_name}' database...")
    db_conn = connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db_name
    )
    db_conn.autocommit = True
    db_cursor = db_conn.cursor()
    
    print("   Enabling pgvector extension...")
    db_cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    
    # Verify extension
    db_cursor.execute(
        "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
    )
    ext_info = db_cursor.fetchone()
    if ext_info:
        print(f"   ✓ pgvector {ext_info[1]} enabled")
    
    db_cursor.close()
    db_conn.close()
    
    # Step 3: Create tables
    print(f"\nStep 3: Creating tables...")
    from app.models.database import init_db
    init_db()
    print("   ✓ Tables created")
    
    print("\n" + "="*60)
    print("✅ Database setup complete!")
    print("="*60)
    print(f"Database: {db_name}")
    print(f"Tables: books, topics")
    print(f"Extension: pgvector {ext_info[1] if ext_info else 'N/A'}")
    print("="*60)
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
