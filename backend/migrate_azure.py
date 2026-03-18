"""
Run migration against Azure PostgreSQL database.
"""
import psycopg2
import os

# Azure PostgreSQL connection string
DATABASE_URL = "postgresql://realai_admin:RealAI%232026!Secure%23DB@real-ai-postgres.postgres.database.azure.com:5432/real_ai?sslmode=require"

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
"""

def main():
    print("=" * 80)
    print("RUNNING MIGRATION AGAINST AZURE POSTGRESQL")
    print("=" * 80)
    
    try:
        print("\n🔄 Connecting to Azure PostgreSQL...")
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        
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
        
        print("\nAzure PostgreSQL - memory_embedding table structure:")
        for row in cursor.fetchall():
            print(f"  {row[0]:<20} {row[1]:<30} nullable={row[2]}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 80)
        print("✅ AZURE DATABASE MIGRATION COMPLETE!")
        print("=" * 80)
        print("\nThe embeddings API should now work correctly.")
        print("Test: https://real-ai-backend.azurewebsites.net/embeddings/session/test/stats")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    main()
