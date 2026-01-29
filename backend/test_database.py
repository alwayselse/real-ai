"""
Test PostgreSQL database connection and table creation.

This script verifies:
1. Database connection is working
2. Tables are created successfully
3. pgvector extension is available
"""
import sys
from sqlalchemy import text, inspect

from app.db.session import engine
from app.db.base import Base
from app.core.config import settings

# Import all models to register them with Base.metadata
from app.db import models  # noqa: F401


def test_connection():
    """Test basic database connectivity."""
    print("=" * 60)
    print("DATABASE CONNECTION TEST")
    print("=" * 60)
    
    print(f"\n1. Testing connection to: {settings.DATABASE_URL}")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connected successfully!")
            print(f"   PostgreSQL version: {version[:50]}...")
            return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False


def test_pgvector():
    """Test pgvector extension availability."""
    print(f"\n2. Testing pgvector extension...")
    try:
        with engine.connect() as conn:
            # Check if extension exists
            result = conn.execute(text(
                "SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';"
            ))
            row = result.fetchone()
            
            if row:
                print(f"✅ pgvector extension installed!")
                print(f"   Version: {row[1]}")
            else:
                print(f"⚠️  pgvector not yet enabled")
                print(f"   Enabling extension...")
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                conn.commit()
                print(f"✅ pgvector extension enabled!")
            return True
    except Exception as e:
        print(f"❌ pgvector test failed: {e}")
        return False


def test_table_creation():
    """Test table creation from models."""
    print(f"\n3. Creating database tables...")
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        # Verify tables were created
        inspector = inspect(engine)
        table_names = inspector.get_table_names()
        
        print(f"✅ Tables created successfully!")
        print(f"   Total tables: {len(table_names)}")
        print(f"\n   Tables created:")
        for table in sorted(table_names):
            print(f"   - {table}")
        
        return True
    except Exception as e:
        print(f"❌ Table creation failed: {e}")
        return False


def test_basic_query():
    """Test basic database operations."""
    print(f"\n4. Testing database operations...")
    try:
        with engine.connect() as conn:
            # Test count query on a table
            result = conn.execute(text("SELECT COUNT(*) FROM trust_events;"))
            count = result.fetchone()[0]
            print(f"✅ Query executed successfully!")
            print(f"   trust_events table has {count} rows")
            return True
    except Exception as e:
        print(f"❌ Query failed: {e}")
        return False


def main():
    """Run all database tests."""
    print("\n🚀 Starting Real-AI Database Setup Tests\n")
    
    tests = [
        ("Connection", test_connection),
        ("pgvector", test_pgvector),
        ("Table Creation", test_table_creation),
        ("Basic Query", test_basic_query),
    ]
    
    results = {}
    for name, test_func in tests:
        results[name] = test_func()
        if not results[name]:
            print(f"\n⚠️  Test '{name}' failed. Stopping here.")
            break
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Database is ready for development.")
        print("\nNext steps:")
        print("1. Start FastAPI server: uvicorn app.main:app --reload")
        print("2. Run probe tests: python test_probes.py")
        print("3. Check API docs: http://localhost:8000/docs")
        return 0
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
