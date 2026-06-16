#!/usr/bin/env python3
"""
Teardown script to destroy all GCP resources created by the travel planner deployment.
Runs terraform destroy and deletes the Artifact Registry repository.
"""

import os
import sys
import subprocess
import shutil
import argparse

def check_command(cmd):
    return shutil.which(cmd) is not None

def main():
    parser = argparse.ArgumentParser(description="Teardown GCP resources for AI Travel Planner")
    parser.add_argument("--project-id", required=True, help="The target GCP Project ID")
    parser.add_argument("--region", default="asia-south1", help="The target GCP Region (default: asia-south1)")
    
    args = parser.parse_args()
    
    if not check_command("gcloud"):
        print("❌ Error: gcloud SDK is not installed or not in PATH.")
        sys.exit(1)
    if not check_command("terraform"):
        print("❌ Error: Terraform is not installed or not in PATH.")
        sys.exit(1)
        
    tf_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraform")
    print(f"🛑 Starting teardown of GCP resources in {tf_dir}...")
    
    # 1. Set project
    subprocess.run(["gcloud", "config", "set", "project", args.project_id], check=True)
    
    # 2. Terraform destroy
    if os.path.exists(tf_dir):
        try:
            print("\n🧱 Running Terraform Destroy...")
            subprocess.run(["terraform", "destroy", "-auto-approve"], cwd=tf_dir, check=True)
            print("✅ Terraform resources destroyed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Terraform destroy failed: {e}")
            
    # 3. Delete Artifact Registry Repository
    repo_name = "travel-planner-repo"
    print(f"\n📦 Deleting Artifact Registry Docker repository '{repo_name}'...")
    try:
        subprocess.run([
            "gcloud", "artifacts", "repositories", "delete", repo_name,
            "--location", args.region, "--project", args.project_id, "--quiet"
        ], check=True)
        print("✅ Artifact Registry repository deleted!")
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Warning: Failed to delete repository: {e}")
        
    print("\n👋 GCP cleanup completed successfully!")

if __name__ == "__main__":
    main()
