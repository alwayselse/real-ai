"""
Database migration script for session memory feature
Adds chat_sessions table and turn_number to conversation_logs
"""
from sqlalchemy import text
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.db.models import ChatSession, ConversationLog

def run_migration():
    """Run the migration"""
    print("🚀 Starting session memory migration...")
    
    # Create all tables (will only create new ones)
    print("📦 Creating chat_sessions table...")
    Base.metadata.create_all(bind=engine)
    
    # Add turn_number column if it doesn't exist
    print("📝 Adding turn_number column to conversation_logs...")
    with SessionLocal() as session:
        try:
            # Check if column exists
            result = session.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='conversation_logs' 
                AND column_name='turn_number'
            """))
            exists = result.fetchone()
            
            if not exists:
                session.execute(text("""
                    ALTER TABLE conversation_logs 
                    ADD COLUMN turn_number INTEGER
                """))
                session.commit()
                print("✅ Added turn_number column")
            else:
                print("ℹ️  turn_number column already exists")
                
        except Exception as e:
            print(f"⚠️  Error adding turn_number: {e}")
            session.rollback()
    
    # Create indexes for performance
    print("⚡ Creating indexes...")
    with SessionLocal() as session:
        try:
            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_chat_sessions_updated 
                ON chat_sessions(updated_at DESC)
            """))
            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_chat_sessions_archived 
                ON chat_sessions(is_archived, updated_at DESC)
            """))
            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_conversation_logs_session_turn 
                ON conversation_logs(session_id, turn_number)
            """))
            session.commit()
            print("✅ Indexes created")
        except Exception as e:
            print(f"⚠️  Error creating indexes: {e}")
            session.rollback()
    
    print("✨ Migration completed successfully!")
    print("\nNext steps:")
    print("1. Restart the backend server")
    print("2. Test session creation via API")
    print("3. Check frontend session sidebar")

if __name__ == "__main__":
    run_migration()
