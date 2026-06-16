#!/usr/bin/env python3
"""
Deployment script to build, package, and deploy all AI Travel Planner microservices.
Supports Docker Compose deployment, Docker Registry pushing, and Kubernetes manifest generation.
"""

import os
import sys
import subprocess
import shutil
import base64
from dotenv import load_dotenv

load_dotenv()

SERVICES = {
    "auth-service": {"dir": "auth-service", "image": "travel-planner-auth", "port": 8001},
    "flight-service": {"dir": "flight-service", "image": "travel-planner-flight", "port": 8003},
    "hotel-service": {"dir": "hotel-service", "image": "travel-planner-hotel", "port": 8004},
    "itinerary-service": {"dir": "itinerary-service", "image": "travel-planner-itinerary", "port": 8005},
    "final-service": {"dir": "final-service", "image": "travel-planner-final", "port": 8006},
    "backend-service": {"dir": "backend-service", "image": "travel-planner-backend", "port": 8002},
    "frontend-service": {"dir": "frontend-service", "image": "travel-planner-web", "port": 8505}
}

def check_command(cmd):
    return shutil.which(cmd) is not None

def deploy_compose():
    """Deploys the application using Docker Compose."""
    if not check_command("docker") or not check_command("docker-compose"):
        print("❌ Error: Docker or Docker Compose is not installed or not running.")
        return False

    print("🚀 Running Docker Compose deployment...")
    try:
        subprocess.run(["docker-compose", "up", "-d", "--build"], check=True)
        print("\n🎉 Deployment successful!")
        print("Use 'docker-compose ps' to check running containers.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Docker Compose deployment failed: {e}")
        return False

def build_and_push_images():
    """Builds and pushes images to a container registry."""
    if not check_command("docker"):
        print("❌ Error: Docker is not installed or daemon is not running.")
        return

    registry = input("Enter container registry prefix (e.g., 'docker.io/myusername' or 'gcr.io/myproject'): ").strip()
    if not registry:
        print("Registry prefix cannot be empty.")
        return

    tag = input("Enter image tag [latest]: ").strip() or "latest"

    print(f"\nBuilding and tagging images for registry: {registry} with tag: {tag}\n")

    for name, config in SERVICES.items():
        image_name = f"{registry}/{config['image']}:{tag}"
        print(f"📦 Building {name} -> {image_name}...")
        try:
            subprocess.run(["docker", "build", "-t", image_name, config["dir"]], check=True)
            print(f"⬆️ Pushing {image_name}...")
            subprocess.run(["docker", "push", image_name], check=True)
            print(f"✅ Successfully pushed {image_name}\n")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error packaging/pushing {name}: {e}")
            return

    print("🎉 All images pushed successfully!")

def generate_k8s_manifests():
    """Generates Kubernetes deployment manifests for all services."""
    k8s_dir = os.path.join(os.getcwd(), "k8s")
    os.makedirs(k8s_dir, exist_ok=True)
    print(f"📂 Generating Kubernetes manifests in {k8s_dir}...")

    # Load keys for secrets
    tavily_key = os.getenv("TAVILY_API_KEY", "")
    aviation_key = os.getenv("AVIATIONSTACK_API_KEY", "")
    groq_key = os.getenv("GROQ_API_KEY", "")
    openai_key = os.getenv("OPENAI_API_KEY", "")

    # Base64 encode secrets for k8s Secret spec
    def b64(val):
        return base64.b64encode(val.encode('utf-8')).decode('utf-8')

    secret_manifest = f"""apiVersion: v1
kind: Secret
metadata:
  name: travel-planner-secrets
type: Opaque
data:
  TAVILY_API_KEY: "{b64(tavily_key)}"
  AVIATIONSTACK_API_KEY: "{b64(aviation_key)}"
  GROQ_API_KEY: "{b64(groq_key)}"
  OPENAI_API_KEY: "{b64(openai_key)}"
"""
    with open(os.path.join(k8s_dir, "secrets.yaml"), "w") as f:
        f.write(secret_manifest)

    # ConfigMap for non-secret vars
    configmap_manifest = """apiVersion: v1
kind: ConfigMap
metadata:
  name: travel-planner-config
data:
  DATABASE_URL: postgresql://postgres:postgres@travel-planner-db:5432/langgraph_memory_demo
  FLIGHT_SERVICE_URL: http://flight:8003
  HOTEL_SERVICE_URL: http://hotel:8004
  ITINERARY_SERVICE_URL: http://itinerary:8005
  FINAL_SERVICE_URL: http://final:8006
  AUTH_SERVICE_URL: http://auth:8001
  BACKEND_SERVICE_URL: http://backend:8002
"""
    with open(os.path.join(k8s_dir, "configmap.yaml"), "w") as f:
        f.write(configmap_manifest)

    # Database Deployment and Service
    db_manifest = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: travel-planner-db
spec:
  replicas: 1
  selector:
    matchLabels:
      app: travel-planner-db
  template:
    metadata:
      labels:
        app: travel-planner-db
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        ports:
        - containerPort: 5432
        env:
        - name: POSTGRES_DB
          value: langgraph_memory_demo
        - name: POSTGRES_USER
          value: postgres
        - name: POSTGRES_PASSWORD
          value: postgres
        volumeMounts:
        - name: pgdata
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: pgdata
        emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: travel-planner-db
spec:
  ports:
  - port: 5432
  selector:
    app: travel-planner-db
"""
    with open(os.path.join(k8s_dir, "db.yaml"), "w") as f:
        f.write(db_manifest)

    # Microservices Deployments
    for name, config in SERVICES.items():
        port = config["port"]
        # Streamlit frontend uses 8501 inside container, but maps to 8505 in compose. K8s will use 8501 containerPort.
        container_port = 8501 if name == "frontend-service" else port
        
        # Determine secret env refs based on service requirements
        env_vars = []
        if name in ["flight-service", "hotel-service", "itinerary-service", "final-service", "backend-service"]:
            env_vars.extend([
                {"name": "TAVILY_API_KEY", "secret": "TAVILY_API_KEY"},
                {"name": "AVIATIONSTACK_API_KEY", "secret": "AVIATIONSTACK_API_KEY"},
                {"name": "GROQ_API_KEY", "secret": "GROQ_API_KEY"},
                {"name": "OPENAI_API_KEY", "secret": "OPENAI_API_KEY"}
            ])

        # Inject DATABASE_URL or service URLs from ConfigMap
        if name in ["auth-service", "backend-service"]:
            env_vars.append({"name": "DATABASE_URL", "config": "DATABASE_URL"})
        
        if name == "backend-service":
            for ref in ["FLIGHT_SERVICE_URL", "HOTEL_SERVICE_URL", "ITINERARY_SERVICE_URL", "FINAL_SERVICE_URL"]:
                env_vars.append({"name": ref, "config": ref})

        if name == "frontend-service":
            for ref in ["AUTH_SERVICE_URL", "BACKEND_SERVICE_URL"]:
                env_vars.append({"name": ref, "config": ref})

        all_envs = ""
        if env_vars:
            all_envs = "        env:\n"
            for ev in env_vars:
                if "secret" in ev:
                    all_envs += f"""        - name: {ev['name']}
          valueFrom:
            secretKeyRef:
              name: travel-planner-secrets
              key: {ev['secret']}\n"""
                elif "config" in ev:
                    all_envs += f"""        - name: {ev['name']}
          valueFrom:
            configMapKeyRef:
              name: travel-planner-config
              key: {ev['config']}\n"""
            # strip trailing newline
            all_envs = all_envs.rstrip()

        # Normalize service name for K8s service selector
        svc_name = name.replace("-service", "")
        
        manifest = f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {svc_name}
spec:
  replicas: 1
  selector:
    matchLabels:
      app: {svc_name}
  template:
    metadata:
      labels:
        app: {svc_name}
    spec:
      containers:
      - name: {svc_name}
        image: {config['image']}:latest
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: {container_port}
{all_envs}
---
apiVersion: v1
kind: Service
metadata:
  name: {svc_name}
spec:
  ports:
  - port: {port}
    targetPort: {container_port}
  selector:
    app: {svc_name}
"""
        with open(os.path.join(k8s_dir, f"{svc_name}.yaml"), "w") as f:
            f.write(manifest)

    print(f"✅ Kubernetes manifests successfully created in {k8s_dir}")
    print("To deploy them to your cluster, run:")
    print(f"  kubectl apply -f {k8s_dir}/")
    
    deploy_choice = input("\nWould you like to deploy these manifests to your current Kubernetes context now? (y/n): ").strip().lower()
    if deploy_choice == 'y':
        if not check_command("kubectl"):
            print("❌ Error: kubectl is not installed or not in your PATH.")
            return
        try:
            subprocess.run(["kubectl", "apply", "-f", k8s_dir], check=True)
            print("🎉 Manifests successfully applied to Kubernetes cluster!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to apply manifests to Kubernetes: {e}")

def main():
    print("🚀 AI Travel Planner Deployment Helper")
    print("======================================")
    print("1. Deploy locally/remotely using Docker Compose")
    print("2. Build and push Docker images to a Container Registry")
    print("3. Generate Kubernetes manifests and deploy to Cluster")
    print("4. Exit")
    
    choice = input("Select an option (1-4): ").strip()
    if choice == "1":
        deploy_compose()
    elif choice == "2":
        build_and_push_images()
    elif choice == "3":
        generate_k8s_manifests()
    else:
        print("Exiting.")

if __name__ == "__main__":
    main()
