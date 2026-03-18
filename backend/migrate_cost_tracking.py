"""
Database migration script to add token tracking columns.

Run this after deploying the code changes:
    python migrate_cost_tracking.py
"""
import os
import sys
from sqlalchemy import create_engine, text

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.config import settings


def run_migration():
    """Add token and cost tracking columns to conversation_logs table."""
    
    print("🔧 Starting migration: Add token tracking columns")
    print(f"Database: {settings.DATABASE_URL}")
    
    engine = create_engine(settings.DATABASE_URL)
    
    migrations = [
        # Add token usage columns
        """
        ALTER TABLE conversation_logs 
        ADD COLUMN IF NOT EXISTS input_tokens INTEGER;
        """,
        """
        ALTER TABLE conversation_logs 
        ADD COLUMN IF NOT EXISTS output_tokens INTEGER;
        """,
        """
        ALTER TABLE conversation_logs 
        ADD COLUMN IF NOT EXISTS total_tokens INTEGER;
        """,
        # Add cost column
        """
        ALTER TABLE conversation_logs 
        ADD COLUMN IF NOT EXISTS estimated_cost_usd DOUBLE PRECISION;
        """,
    ]
    
    try:
        with engine.connect() as conn:
            for i, migration in enumerate(migrations, 1):
                print(f"\n[{i}/{len(migrations)}] Executing migration...")
                conn.execute(text(migration))
                conn.commit()
                print(f"✅ Migration {i} completed")
        
        print("\n" + "="*60)
        print("✅ All migrations completed successfully!")
        print("="*60)
        
        # Verify columns
        print("\n📊 Verifying new columns...")
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'conversation_logs' 
                AND column_name IN ('input_tokens', 'output_tokens', 'total_tokens', 'estimated_cost_usd')
                ORDER BY column_name;
            """))
            
            columns = result.fetchall()
            if columns:
                print("\n✅ Columns successfully added:")
                for col in columns:
                    print(f"   - {col[0]}: {col[1]}")
            else:
                print("⚠️  Warning: Could not verify columns (might be normal for SQLite)")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_migration()
