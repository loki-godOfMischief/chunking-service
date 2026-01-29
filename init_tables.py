#!/usr/bin/env python3
"""Initialize database tables."""
import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.models.database import init_db

print("🔧 Initializing database tables...")
print("")

try:
    init_db()
    print("✅ Database tables created successfully!")
    print("")
    print("Tables created:")
    print("  - books")
    print("  - topics")
    print("  - vector_store (will be created by LlamaIndex)")
except Exception as e:
    print(f"❌ Error creating tables: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
