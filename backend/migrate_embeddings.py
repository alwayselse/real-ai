"""
Database migration: Add vector embeddings support

This script migrates the memory_embedding table to use pgvector.

Changes:
1. Alter embedding column from String to Vector(768)
2. Add session chat columns (session_id, turn_number, conversation_id, content_text)
3. Make memory_id nullable (not required for session_chat type)
4. Create index on session_id for fast lookups

Run this script manually against Azure PostgreSQL:
1. Ensure pgvector extension is enabled
2. Execute SQL statements below
"""

MIGRATION_SQL = """
-- Step 1: Drop existing column and recreate with Vector type
ALTER TABLE memory_embedding 
DROP COLUMN IF EXISTS embedding;

ALTER TABLE memory_embedding 
ADD COLUMN embedding vector(768);

-- Step 2: Make memory_id nullable
ALTER TABLE memory_embedding 
ALTER COLUMN memory_id DROP NOT NULL;

-- Step 3: Add session chat columns
ALTER TABLE memory_embedding 
ADD COLUMN IF NOT EXISTS session_id VARCHAR;

ALTER TABLE memory_embedding 
ADD COLUMN IF NOT EXISTS turn_number INTEGER;

ALTER TABLE memory_embedding 
ADD COLUMN IF NOT EXISTS conversation_id VARCHAR;

ALTER TABLE memory_embedding 
ADD COLUMN IF NOT EXISTS content_text TEXT;

-- Step 4: Create index on session_id for fast filtering
CREATE INDEX IF NOT EXISTS idx_memory_embedding_session_id 
ON memory_embedding(session_id);

-- Step 5: Create HNSW index for fast vector similarity search
-- (Optional: Creates approximate nearest neighbor index for performance)
-- Uncomment when you have > 1000 embeddings
-- CREATE INDEX ON memory_embedding 
-- USING hnsw (embedding vector_cosine_ops)
-- WITH (m = 16, ef_construction = 64);

-- Step 6: Verify changes
SELECT 
    column_name, 
    data_type, 
    is_nullable
FROM information_schema.columns
WHERE table_name = 'memory_embedding'
ORDER BY ordinal_position;
"""


if __name__ == "__main__":
    print("=" * 80)
    print("MEMORY EMBEDDING MIGRATION SCRIPT")
    print("=" * 80)
    print("\nThis script modifies the memory_embedding table to support vector embeddings.")
    print("\n⚠️  WARNING: This migration will drop the existing 'embedding' column!")
    print("   (Currently it's just a String placeholder, so no data loss)\n")
    print("=" * 80)
    print("\nSQL STATEMENTS TO EXECUTE:\n")
    print(MIGRATION_SQL)
    print("=" * 80)
    print("\nEXECUTION OPTIONS:\n")
    print("Option 1 - Azure Portal:")
    print("  1. Go to Azure Portal > PostgreSQL Database")
    print("  2. Open Query Editor")
    print("  3. Copy-paste the SQL above")
    print("  4. Execute\n")
    print("Option 2 - Command Line (psql):")
    print('  psql "postgresql://realai_admin:RealAI%232026!Secure%23DB@real-ai-postgres.postgres.database.azure.com:5432/real_ai?sslmode=require"')
    print("  Then paste the SQL above\n")
    print("Option 3 - Python (psycopg2):")
    print("  Run the execute_migration() function below\n")
    print("=" * 80)


def execute_migration():
    """
    Execute migration using psycopg2.
    
    Usage:
        from migrate_embeddings import execute_migration
        execute_migration()
    """
    import psycopg2
    from app.core.config import settings
    
    print("\n🔄 Connecting to database...")
    conn = psycopg2.connect(settings.DATABASE_URL)
    cursor = conn.cursor()
    
    try:
        print("🔄 Executing migration...")
        cursor.execute(MIGRATION_SQL)
        conn.commit()
        print("✅ Migration completed successfully!")
        
        print("\n📊 Verifying table structure...")
        cursor.execute("""
            SELECT 
                column_name, 
                data_type, 
                is_nullable
            FROM information_schema.columns
            WHERE table_name = 'memory_embedding'
            ORDER BY ordinal_position
        """)
        
        print("\nTable structure:")
        for row in cursor.fetchall():
            print(f"  {row[0]:<20} {row[1]:<20} nullable={row[2]}")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Migration failed: {e}")
        raise
    
    finally:
        cursor.close()
        conn.close()
