#!/usr/bin/env python3
"""
Master script to deploy the AI Travel Planner to GCP with a single click.
Builds and pushes Docker images to GCP Artifact Registry, provisions GCP resources 
via Terraform (private database VM + VPC connector + 7 Cloud Run microservices), 
and returns the final frontend Streamlit URL.
"""

import os
import sys
import subprocess
import shutil
import time
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

# Load credentials from root .env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

SERVICES = {
    "auth-service": {"dir": "auth-service", "image": "travel-planner-auth"},
    "flight-service": {"dir": "flight-service", "image": "travel-planner-flight"},
    "hotel-service": {"dir": "hotel-service", "image": "travel-planner-hotel"},
    "itinerary-service": {"dir": "itinerary-service", "image": "travel-planner-itinerary"},
    "final-service": {"dir": "final-service", "image": "travel-planner-final"},
    "backend-service": {"dir": "backend-service", "image": "travel-planner-backend"},
    "frontend-service": {"dir": "frontend-service", "image": "travel-planner-web"}
}

def check_command(cmd):
    return shutil.which(cmd) is not None

def enable_gcp_apis(project_id):
    """Enables required APIs in the GCP Project."""
    print("🔌 Enabling required GCP APIs (Compute, Cloud Run, Artifact Registry, VPC Access)...")
    apis = [
        "compute.googleapis.com",
        "run.googleapis.com",
        "artifactregistry.googleapis.com",
        "vpcaccess.googleapis.com"
      ]
    try:
        subprocess.run(["gcloud", "services", "enable"] + apis, check=True)
        print("✅ GCP APIs successfully enabled!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to enable GCP APIs: {e}")
        sys.exit(1)

def create_artifact_registry(project_id, region, repo_name):
    """Creates the Artifact Registry Docker repository if it doesn't exist."""
    print(f"📦 Checking Artifact Registry Docker repository '{repo_name}' in region '{region}'...")
    try:
        # Check if exists
        res = subprocess.run([
            "gcloud", "artifacts", "repositories", "describe", repo_name,
            "--location", region, "--project", project_id
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        if res.returncode != 0:
            print(f"➕ Repository '{repo_name}' not found. Creating...")
            subprocess.run([
                "gcloud", "artifacts", "repositories", "create", repo_name,
                "--repository-format=docker", "--location", region,
                "--description=Docker repository for travel planner microservices",
                "--project", project_id
            ], check=True)
            print(f"✅ Created Artifact Registry repository '{repo_name}'!")
        else:
            print("✅ Repository already exists.")
            
        # Configure docker credential helper
        print("🔐 Configuring Docker credentials for Artifact Registry...")
        subprocess.run(["gcloud", "auth", "configure-docker", f"{region}-docker.pkg.dev", "--quiet"], check=True)
        print("✅ Docker configuration updated!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to setup Artifact Registry: {e}")
        sys.exit(1)

def build_and_push_service(name, config, registry_prefix, project_id, root_dir):
    """Builds and pushes a single microservice container to Artifact Registry."""
    dir_path = os.path.join(root_dir, config["dir"])
    image_tag = f"{registry_prefix}/{config['image']}:latest"
    
    print(f"🐳 Building container {name} -> {image_tag}...")
    start_time = time.time()
    try:
        # Build image
        subprocess.run(["docker", "build", "--platform", "linux/amd64", "-t", image_tag, dir_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        # Push image
        print(f"⬆️ Pushing container {image_tag} to GCP...")
        subprocess.run(["docker", "push", image_tag], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        duration = time.time() - start_time
        print(f"✅ Successfully built and pushed {name} in {duration:.1f}s")
        return name, True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during building/pushing {name}: {e.stderr.decode('utf-8') if e.stderr else e}")
        return name, False

def run_terraform_deployment(project_id, region, prefix, db_password, root_dir):
    """Generates variables and executes Terraform apply."""
    tf_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraform")
    print(f"\n🧱 Initializing and applying Terraform manifests inside {tf_dir}...")
    
    # Check for API Keys in environment/env variables
    tavily_key = os.getenv("TAVILY_API_KEY", "")
    groq_key = os.getenv("GROQ_API_KEY", "")
    aviation_key = os.getenv("AVIATIONSTACK_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")
    
    if not tavily_key or not groq_key or not aviation_key:
        print("⚠️ Warning: Missing required API keys in root .env file.")
        print("Please configure TAVILY_API_KEY, GROQ_API_KEY, and AVIATIONSTACK_API_KEY.")
        sys.exit(1)
        
    # Write terraform.tfvars
    tfvars_path = os.path.join(tf_dir, "terraform.tfvars")
    tfvars_content = f"""project_id            = "{project_id}"
region                = "{region}"
prefix                = "{prefix}"
database_password     = "{db_password}"
tavily_api_key        = "{tavily_key}"
groq_api_key          = "{groq_key}"
aviationstack_api_key = "{aviation_key}"
openai_api_key        = "{openai_key}"
"""
    with open(tfvars_path, "w") as f:
        f.write(tfvars_content)
        
    try:
        # Terraform init
        subprocess.run(["terraform", "init"], cwd=tf_dir, check=True)
        # Terraform apply
        subprocess.run(["terraform", "apply", "-auto-approve"], cwd=tf_dir, check=True)
        print("✅ Terraform resources successfully applied!")
        
        # Get Outputs
        outputs = subprocess.check_output(["terraform", "output", "-json"], cwd=tf_dir).decode("utf-8")
        import json
        out_dict = json.loads(outputs)
        frontend_url = out_dict.get("frontend_url", {}).get("value", "")
        db_private_ip = out_dict.get("database_private_ip", {}).get("value", "")
        
        return frontend_url, db_private_ip
    except subprocess.CalledProcessError as e:
        print(f"❌ Terraform run failed: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="One-click GCP deployment for AI Travel Planner")
    parser.add_argument("--project-id", required=True, help="The target GCP Project ID")
    parser.add_argument("--region", default="asia-south1", help="The target GCP Region (default: asia-south1)")
    parser.add_argument("--prefix", default="travel-planner", help="Resource prefix naming (default: travel-planner)")
    parser.add_argument("--db-password", default="postgres123", help="PostgreSQL database password")
    
    args = parser.parse_args()
    
    if not check_command("gcloud"):
        print("❌ Error: gcloud SDK is not installed or not in PATH.")
        sys.exit(1)
    if not check_command("docker"):
        print("❌ Error: Docker is not installed or docker daemon is not running.")
        sys.exit(1)
    if not check_command("terraform"):
        print("❌ Error: Terraform is not installed or not in PATH.")
        sys.exit(1)
        
    start_time = time.time()
    
    # Project root
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 1. Set current project active
    print(f"⚙️ Setting active GCP Project: {args.project_id}...")
    subprocess.run(["gcloud", "config", "set", "project", args.project_id], check=True)
    
    # 2. Enable APIs
    enable_gcp_apis(args.project_id)
    
    # 3. Create Artifact Registry Docker repository
    repo_name = "travel-planner-repo"
    create_artifact_registry(args.project_id, args.region, repo_name)
    
    # 4. Build and push containers in parallel
    registry_prefix = f"{args.region}-docker.pkg.dev/{args.project_id}/{repo_name}"
    print(f"\n🚀 Starting parallel builds and pushes to registry: {registry_prefix}...")
    
    build_success = True
    with ThreadPoolExecutor(max_workers=len(SERVICES)) as executor:
        futures = {executor.submit(build_single_service_fn, name, config, registry_prefix, args.project_id, root_dir): name 
                   for name, config in SERVICES.items()}
        for future in as_completed(futures):
            name, success = future.result()
            if not success:
                build_success = False

    if not build_success:
        print("❌ Building or pushing containers failed. Aborting GCP deployment.")
        sys.exit(1)
        
    # 5. Run Terraform apply
    frontend_url, db_private_ip = run_terraform_deployment(
        args.project_id, args.region, args.prefix, args.db_password, root_dir
    )
    
    duration = time.time() - start_time
    print("\n🎉 GCP Deployment completed successfully!")
    print("==================================================")
    print(f"⏱️ Total Time: {duration/60:.1f} minutes")
    print(f"🐘 Database Private IP: {db_private_ip}")
    print(f"🌎 Public Web App URL:  {frontend_url}")
    print("==================================================")

def build_single_service_fn(name, config, registry_prefix, project_id, root_dir):
    return build_and_push_service(name, config, registry_prefix, project_id, root_dir)

if __name__ == "__main__":
    main()
