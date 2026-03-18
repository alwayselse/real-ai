"""
Complete deployment script for embeddings feature to Azure.

This script:
1. Runs database migration
2. Builds Docker image v1.2
3. Pushes to Azure Container Registry
4. Updates Azure Web App
"""
import subprocess
import sys
import psycopg2
from app.core.config import settings


def run_command(cmd, description):
    """Run shell command and handle errors."""
    print(f"\n{'='*80}")
    print(f"🔄 {description}")
    print(f"{'='*80}")
    print(f"Command: {cmd}\n")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    
    if result.returncode != 0:
        print(f"❌ Error: {result.stderr}")
        return False
    
    print(f"✅ {description} completed")
    return True


def migrate_database():
    """Run database migration."""
    print(f"\n{'='*80}")
    print("🔄 DATABASE MIGRATION")
    print(f"{'='*80}")
    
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

    -- Step 4: Create index on session_id
    CREATE INDEX IF NOT EXISTS idx_memory_embedding_session_id 
    ON memory_embedding(session_id);
    """
    
    try:
        print("Connecting to database...")
        conn = psycopg2.connect(settings.DATABASE_URL)
        cursor = conn.cursor()
        
        print("Executing migration...")
        cursor.execute(MIGRATION_SQL)
        conn.commit()
        
        print("\n✅ Migration completed successfully!")
        
        # Verify
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'memory_embedding'
            ORDER BY ordinal_position
        """)
        
        print("\nTable structure:")
        for row in cursor.fetchall():
            print(f"  {row[0]:<20} {row[1]:<20} nullable={row[2]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False


def build_docker_image():
    """Build Docker image."""
    return run_command(
        "docker build -t real-ai-backend:v1.2 .",
        "Building Docker image v1.2"
    )


def tag_and_push_to_acr():
    """Tag and push to Azure Container Registry."""
    if not run_command(
        "docker tag real-ai-backend:v1.2 realaiacr.azurecr.io/real-ai-backend:v1.2",
        "Tagging image for ACR"
    ):
        return False
    
    if not run_command(
        "az acr login --name realaiacr",
        "Logging into ACR"
    ):
        return False
    
    return run_command(
        "docker push realaiacr.azurecr.io/real-ai-backend:v1.2",
        "Pushing image to ACR"
    )


def update_azure_webapp():
    """Update Azure Web App to use new container."""
    return run_command(
        'az webapp config container set '
        '--name real-ai-backend '
        '--resource-group real-ai-rg '
        '--docker-custom-image-name realaiacr.azurecr.io/real-ai-backend:v1.2',
        "Updating Azure Web App container"
    )


def restart_webapp():
    """Restart Azure Web App."""
    return run_command(
        "az webapp restart --name real-ai-backend --resource-group real-ai-rg",
        "Restarting Web App"
    )


def main():
    """Execute full deployment."""
    print("\n" + "="*80)
    print("EMBEDDINGS FEATURE DEPLOYMENT TO AZURE")
    print("="*80)
    print("\nThis will:")
    print("  1. Migrate database (add vector column)")
    print("  2. Build Docker image v1.2")
    print("  3. Push to Azure Container Registry")
    print("  4. Update Azure Web App")
    print("  5. Restart application")
    
    response = input("\n⚠️  Continue? (yes/no): ")
    if response.lower() != "yes":
        print("Deployment cancelled.")
        sys.exit(0)
    
    # Step 1: Migrate database
    if not migrate_database():
        print("\n❌ Deployment failed at database migration")
        sys.exit(1)
    
    # Step 2: Build Docker image
    if not build_docker_image():
        print("\n❌ Deployment failed at Docker build")
        sys.exit(1)
    
    # Step 3: Push to ACR
    if not tag_and_push_to_acr():
        print("\n❌ Deployment failed at ACR push")
        sys.exit(1)
    
    # Step 4: Update Web App
    if not update_azure_webapp():
        print("\n❌ Deployment failed at Web App update")
        sys.exit(1)
    
    # Step 5: Restart
    if not restart_webapp():
        print("\n❌ Deployment failed at restart")
        sys.exit(1)
    
    # Success
    print("\n" + "="*80)
    print("✅ DEPLOYMENT SUCCESSFUL!")
    print("="*80)
    print("\nEmbeddings Feature Deployed:")
    print("  • Vector embeddings storage (768-dim)")
    print("  • Cloudflare Workers AI integration")
    print("  • Semantic search API")
    print("\nNew Endpoints:")
    print("  POST /embeddings/store-conversation")
    print("  POST /embeddings/search")
    print("  GET  /embeddings/session/{session_id}/stats")
    print("\nLive URL:")
    print("  https://real-ai-backend.azurewebsites.net/docs")
    print("\n⏳ Wait 2-3 minutes for container to start, then test:")
    print("  curl https://real-ai-backend.azurewebsites.net/embeddings/session/test/stats")
    print("="*80)


if __name__ == "__main__":
    main()
