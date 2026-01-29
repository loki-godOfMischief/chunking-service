#!/usr/bin/env python3
"""Test script to verify all imports work."""
import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

print("Testing imports...")

try:
    from dotenv import load_dotenv
    print("✅ dotenv")
    load_dotenv()
except Exception as e:
    print(f"❌ dotenv: {e}")
    sys.exit(1)

try:
    from llama_parse import LlamaParse
    print("✅ LlamaParse")
except Exception as e:
    print(f"❌ LlamaParse: {e}")
    sys.exit(1)

try:
    from llama_index.core.node_parser import HierarchicalNodeParser
    print("✅ HierarchicalNodeParser")
except Exception as e:
    print(f"❌ HierarchicalNodeParser: {e}")
    sys.exit(1)

try:
    from app.config import settings
    print("✅ app.config")
except Exception as e:
    print(f"❌ app.config: {e}")
    sys.exit(1)

try:
    from app.services.toc_extraction import TOCExtractionService
    print("✅ TOCExtractionService")
except Exception as e:
    print(f"❌ TOCExtractionService: {e}")
    sys.exit(1)

try:
    from app.services.vector_store import VectorStoreService
    print("✅ VectorStoreService")
except Exception as e:
    print(f"❌ VectorStoreService: {e}")
    sys.exit(1)

try:
    from app.models.database import get_db
    db = next(get_db())
    print("✅ Database connection")
    db.close()
except Exception as e:
    print(f"❌ Database: {e}")
    sys.exit(1)

print("\n✅ All imports successful!")
