"""
Test Azure PostgreSQL connection and create pgvector extension
Run this after Azure PostgreSQL server is created
"""
import os
from sqlalchemy import create_engine, text

# Azure PostgreSQL connection string
DATABASE_URL = "postgresql://realai_admin:RealAI%232026!Secure%23DB@real-ai-postgres.postgres.database.azure.com:5432/real_ai?sslmode=require"

print("🔍 Testing Azure PostgreSQL Connection...")
print(f"📍 Server: real-ai-postgres.postgres.database.azure.com")
print(f"📍 Database: real_ai")
print(f"📍 Location: East Asia")
print("-" * 60)

try:
    # Create engine
    engine = create_engine(DATABASE_URL, echo=False)
    
    # Test connection
    with engine.connect() as conn:
        # Test 1: Basic connection
        result = conn.execute(text("SELECT version()"))
        version = result.scalar()
        print(f"✅ Connection successful!")
        print(f"   PostgreSQL Version: {version[:50]}...")
        
        # Test 2: Create pgvector extension
        print("\n🔧 Creating pgvector extension...")
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
        print("✅ pgvector extension created!")
        
        # Test 3: Verify extension
        result = conn.execute(text("SELECT extversion FROM pg_extension WHERE extname = 'vector'"))
        vector_version = result.scalar()
        print(f"✅ pgvector version: {vector_version}")
        
        # Test 4: Create all tables from models
        print("\n📦 Creating database tables...")
        from app.db.base import Base
        from app.db.session import get_engine
        
        # Use Azure engine for table creation
        Base.metadata.create_all(bind=engine)
        
        # Count tables
        result = conn.execute(text("""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        table_count = result.scalar()
        print(f"✅ {table_count} tables created successfully!")
        
        # List all tables
        result = conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """))
        tables = [row[0] for row in result.fetchall()]
        print("\n📋 Tables created:")
        for i, table in enumerate(tables, 1):
            print(f"   {i}. {table}")
        
        print("\n" + "=" * 60)
        print("🎉 Azure PostgreSQL setup complete!")
        print("=" * 60)
        print("\n📝 Connection String for .env.production:")
        print("DATABASE_URL=" + DATABASE_URL)
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\n💡 Troubleshooting:")
    print("1. Check firewall rules: az postgres flexible-server firewall-rule list")
    print("2. Verify server is running: az postgres flexible-server show")
    print("3. Check credentials in connection string")
