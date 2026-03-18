"""
Migration script to add projects table and project_id to chat_sessions
Run this after deploying the new code
"""
import os
from sqlalchemy import create_engine, text

# Get database URL from environment
database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("❌ DATABASE_URL environment variable not set")
    exit(1)

engine = create_engine(database_url)

def run_migration():
    """Run the migration"""
    print("🔄 Starting projects migration...")
    
    with engine.begin() as conn:
        # Create projects table
        print("Creating projects table...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS projects (
                id VARCHAR PRIMARY KEY,
                name VARCHAR(500) NOT NULL,
                description TEXT,
                created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
                session_count INTEGER DEFAULT 0,
                memory_count INTEGER DEFAULT 0
            )
        """))
        
        # Add project_id column to chat_sessions if it doesn't exist
        print("Adding project_id to chat_sessions...")
        conn.execute(text("""
            DO $$ 
            BEGIN 
                BEGIN
                    ALTER TABLE chat_sessions ADD COLUMN project_id VARCHAR;
                EXCEPTION
                    WHEN duplicate_column THEN 
                        RAISE NOTICE 'column project_id already exists in chat_sessions';
                END;
            END $$;
        """))
        
        # Create index on project_id for faster queries
        print("Creating index on project_id...")
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_chat_sessions_project_id 
            ON chat_sessions(project_id)
        """))
        
        # Update ProjectMemory table to use string IDs if needed
        print("Updating project_memory table...")
        conn.execute(text("""
            DO $$ 
            BEGIN 
                BEGIN
                    ALTER TABLE project_memory ALTER COLUMN project_id TYPE VARCHAR;
                EXCEPTION
                    WHEN OTHERS THEN 
                        RAISE NOTICE 'project_memory.project_id already VARCHAR or other issue';
                END;
            END $$;
        """))
        
        print("✅ Projects migration completed successfully!")

if __name__ == "__main__":
    try:
        run_migration()
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        raise
