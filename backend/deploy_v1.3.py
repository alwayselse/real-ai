"""
Deploy v1.3 with all complete features to Azure.

New in v1.3:
- Memory contradictions & overclaims integrated
- Session context auto-injection via embeddings
- Trust metrics dashboard API
- Memory candidate review workflow
- User corrections → memory pipeline
- Probe transparency API
"""
import subprocess
import sys

def run_command(cmd, description):
    """Run shell command and handle errors."""
    print(f"\n{'='*80}")
    print(f"🔄 {description}")
    print(f"{'='*80}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    
    if result.returncode != 0:
        print(f"❌ Error: {result.stderr}")
        return False
    
    print(f"✅ {description} completed")
    return True


def main():
    print("\n" + "="*80)
    print("DEPLOYING v1.3 TO AZURE")
    print("="*80)
    print("\n🚀 New Features:")
    print("  ✅ Memory contradictions & overclaims detection")
    print("  ✅ Session context auto-injection")
    print("  ✅ Trust metrics dashboard")
    print("  ✅ Memory candidate workflow")
    print("  ✅ User corrections pipeline")
    print("  ✅ Probe transparency API")
    
    response = input("\n⚠️  Continue deployment? (yes/no): ")
    if response.lower() != "yes":
        print("Deployment cancelled.")
        sys.exit(0)
    
    # Build Docker image
    if not run_command(
        "docker build -t real-ai-backend:v1.3 .",
        "Building Docker image v1.3"
    ):
        sys.exit(1)
    
    # Tag for ACR
    if not run_command(
        "docker tag real-ai-backend:v1.3 realaiacr.azurecr.io/real-ai-backend:v1.3",
        "Tagging image for ACR"
    ):
        sys.exit(1)
    
    # Login to ACR
    if not run_command(
        "az acr login --name realaiacr",
        "Logging into ACR"
    ):
        sys.exit(1)
    
    # Push to ACR
    if not run_command(
        "docker push realaiacr.azurecr.io/real-ai-backend:v1.3",
        "Pushing image to ACR"
    ):
        sys.exit(1)
    
    # Update Web App
    if not run_command(
        'az webapp config container set '
        '--name real-ai-backend '
        '--resource-group real-ai-rg '
        '--docker-custom-image-name realaiacr.azurecr.io/real-ai-backend:v1.3',
        "Updating Azure Web App container"
    ):
        sys.exit(1)
    
    # Restart Web App
    if not run_command(
        "az webapp restart --name real-ai-backend --resource-group real-ai-rg",
        "Restarting Web App"
    ):
        sys.exit(1)
    
    # Success
    print("\n" + "="*80)
    print("✅ DEPLOYMENT SUCCESSFUL!")
    print("="*80)
    print("\n📦 Version: v1.3")
    print("\n🆕 New Endpoints:")
    print("  • GET  /trust/metrics - Trust dashboard")
    print("  • GET  /trust/models - Model trust comparison")
    print("  • GET  /trust/domains - Domain trust metrics")
    print("  • GET  /trust/trends - Trust trends over time")
    print("  • GET  /memory-candidates/pending - List pending candidates")
    print("  • GET  /analysis/{request_id}/probe-reports - Probe transparency")
    print("\n🔧 Enhanced Endpoints:")
    print("  • POST /analysis/generate-with-probes - Now includes:")
    print("    - Memory contradictions detection")
    print("    - Overclaims detection")
    print("    - Automatic session context injection")
    print("    - Automatic embedding storage")
    print("  • POST /corrections - Now auto-creates memory candidates")
    print("\n🌐 Live URL:")
    print("  https://real-ai-backend.azurewebsites.net/docs")
    print("\n⏳ Wait 2-3 minutes for container to start")
    print("="*80)


if __name__ == "__main__":
    main()
