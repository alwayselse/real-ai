"""
Azure database migration script for cost tracking columns.

Run this after deploying v1.4:
    python migrate_cost_tracking_azure.py
"""
import os
import sys
from sqlalchemy import create_engine, text

# Azure PostgreSQL connection string
AZURE_DB_URL = "postgresql://realai_user:AVNS_s5G2hOLKJGr5z05uT3d@real-ai-db-real-ai-db.l.aivencloud.com:23988/real_ai?sslmode=require"


def run_migration():
    """Add token and cost tracking columns to conversation_logs table."""
    
    print("🔧 Starting Azure migration: Add token tracking columns")
    print(f"Database: Azure PostgreSQL")
    
    engine = create_engine(AZURE_DB_URL)
    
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
                print("⚠️  Warning: Could not verify columns")
        
        print("\n🎉 Azure migration complete!")
        print("💰 Cost tracking is now enabled!")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_migration()
