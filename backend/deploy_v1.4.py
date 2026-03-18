"""
Deploy v1.4: Cost Analytics & Token Tracking
"""
import os
import subprocess
import time


def run_command(cmd, description):
    """Run shell command and print output."""
    print(f"\n{'='*60}")
    print(f"🔧 {description}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Failed: {result.stderr}")
        return False
    print(result.stdout)
    return True


def main():
    print("\n" + "="*60)
    print("🚀 Deploying v1.4: Cost Analytics & Token Tracking")
    print("="*60)
    
    steps = [
        # Build Docker image
        (
            "docker build -t realaiacr.azurecr.io/real-ai-backend:v1.4 .",
            "Building Docker image v1.4"
        ),
        # Push to ACR
        (
            "docker push realaiacr.azurecr.io/real-ai-backend:v1.4",
            "Pushing to Azure Container Registry"
        ),
        # Update Web App
        (
            "az webapp config container set --name real-ai-backend "
            "--resource-group real-ai-rg "
            "--docker-custom-image-name realaiacr.azurecr.io/real-ai-backend:v1.4",
            "Updating Azure Web App configuration"
        ),
        # Restart Web App
        (
            "az webapp restart --name real-ai-backend --resource-group real-ai-rg",
            "Restarting Azure Web App"
        ),
    ]
    
    for cmd, description in steps:
        if not run_command(cmd, description):
            print("\n❌ Deployment failed!")
            return False
        time.sleep(2)
    
    print("\n" + "="*60)
    print("✅ Deployment Complete!")
    print("="*60)
    print("\n📋 What's New in v1.4:")
    print("   • Token usage tracking (input/output/total)")
    print("   • Cost calculation per request")
    print("   • Cost summary with model/provider breakdowns")
    print("   • Daily cost trends")
    print("   • AI-powered cost forecasting")
    print("   • Model pricing API")
    print("\n🔧 Post-Deployment:")
    print("   1. Wait 2-3 minutes for container startup")
    print("   2. Run database migration: python migrate_cost_tracking_azure.py")
    print("   3. Test endpoints: /cost/summary, /cost/forecast")
    print("\n🌐 Application URL: https://real-ai-backend.azurewebsites.net")
    print("📚 API Docs: https://real-ai-backend.azurewebsites.net/docs")
    print("="*60)
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
