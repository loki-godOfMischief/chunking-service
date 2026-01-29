#!/usr/bin/env python3
"""Test database connection."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings
from app.models.database import engine

print(f"Testing connection to: {settings.database_url}")
print("")

try:
    with engine.connect() as conn:
        result = conn.execute("SELECT current_database(), version();")
        row = result.fetchone()
        print(f"✅ Connected successfully!")
        print(f"   Database: {row[0]}")
        print(f"   PostgreSQL version: {row[1][:50]}...")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    sys.exit(1)
