#!/usr/bin/env python3
"""
Kubernetes fast deployment script for kind cluster.
Builds docker images in parallel, loads them directly into kind,
generates and applies manifests, and rollouts restarts.
"""

import os
import sys
import subprocess
import shutil
import base64
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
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

CLUSTER_NAME = "cwvj-k8s"

def check_command(cmd):
    return shutil.which(cmd) is not None

def generate_k8s_manifests():
    """Generates Kubernetes deployment manifests for all services."""
    k8s_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "k8s")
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
        container_port = 8501 if name == "frontend-service" else port
        
        env_vars = []
        if name in ["flight-service", "hotel-service", "itinerary-service", "final-service", "backend-service"]:
            env_vars.extend([
                {"name": "TAVILY_API_KEY", "secret": "TAVILY_API_KEY"},
                {"name": "AVIATIONSTACK_API_KEY", "secret": "AVIATIONSTACK_API_KEY"},
                {"name": "GROQ_API_KEY", "secret": "GROQ_API_KEY"},
                {"name": "OPENAI_API_KEY", "secret": "OPENAI_API_KEY"}
            ])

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
            all_envs = all_envs.rstrip()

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

    print("✅ Kubernetes manifests successfully created!")

def build_single_image(name, config):
    """Builds a single docker image."""
    image_tag = f"{config['image']}:latest"
    print(f"📦 Building {name} ({image_tag})...")
    start_time = time.time()
    try:
        subprocess.run(["docker", "build", "-t", image_tag, config["dir"]], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        duration = time.time() - start_time
        print(f"✅ Successfully built {name} in {duration:.1f}s")
        return name, image_tag, True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to build {name}: {e.stderr.decode('utf-8')}")
        return name, image_tag, False

def load_single_image(name, image_tag):
    """Loads a single image into the kind cluster."""
    print(f"⬆️ Loading {image_tag} into kind cluster '{CLUSTER_NAME}'...")
    start_time = time.time()
    try:
        subprocess.run(["kind", "load", "docker-image", image_tag, "--name", CLUSTER_NAME], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        duration = time.time() - start_time
        print(f"✅ Successfully loaded {image_tag} into kind in {duration:.1f}s")
        return name, True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to load {image_tag} into kind: {e.stderr.decode('utf-8')}")
        return name, False

def deploy_k8s():
    """Main deployment coordinator."""
    if not check_command("docker"):
        print("❌ Error: Docker is not running or not installed.")
        sys.exit(1)
    if not check_command("kind"):
        print("❌ Error: kind is not installed.")
        sys.exit(1)
    if not check_command("kubectl"):
        print("❌ Error: kubectl is not installed.")
        sys.exit(1)

    overall_start = time.time()

    # 1. Generate Manifests
    generate_k8s_manifests()

    # 2. Build Docker images in parallel
    print("\n🚀 Starting parallel builds of all 7 microservices...")
    build_success = True
    images_to_load = []
    
    with ThreadPoolExecutor(max_workers=len(SERVICES)) as executor:
        futures = {executor.submit(build_single_image, name, config): name for name, config in SERVICES.items()}
        for future in as_completed(futures):
            name, image_tag, success = future.result()
            if not success:
                build_success = False
            else:
                images_to_load.append((name, image_tag))

    if not build_success:
        print("❌ Build failed. Aborting deployment.")
        sys.exit(1)

    # 3. Load images into kind in parallel (max 3 at a time to prevent system resource exhaustion/locks)
    print("\n🚀 Loading images into kind cluster...")
    load_success = True
    
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(load_single_image, name, tag): name for name, tag in images_to_load}
        for future in as_completed(futures):
            name, success = future.result()
            if not success:
                load_success = False

    if not load_success:
        print("❌ Loading images into kind failed. Aborting deployment.")
        sys.exit(1)

    # 4. Apply manifesting files to Cluster
    print("\n🚀 Applying manifests to Kubernetes cluster...")
    k8s_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "k8s")
    try:
        subprocess.run(["kubectl", "apply", "-f", k8s_dir], check=True)
        print("✅ Manifests applied successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to apply manifests: {e}")
        sys.exit(1)

    # 5. Rollout restart deployments to ensure the newly loaded images are running
    print("\n🚀 Rollout restarting deployments to update containers...")
    deployments = [name.replace("-service", "") for name in SERVICES.keys()]
    try:
        subprocess.run(["kubectl", "rollout", "restart", "deployment"] + deployments, check=True)
        print("✅ Deployments rollout restart triggered successfully!")
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Failed to trigger rollout restart: {e}")

    # 6. Verify status
    print("\n⏳ Waiting briefly for rollouts to progress...")
    time.sleep(2)
    try:
        subprocess.run(["kubectl", "get", "pods"], check=True)
    except Exception:
        pass

    overall_duration = time.time() - overall_start
    print(f"\n🎉 Kubernetes deployment completed successfully in {overall_duration:.1f}s!")
    print("--------------------------------------------------")
    print("Frontend URL: http://localhost:8505")
    print("--------------------------------------------------")

if __name__ == "__main__":
    deploy_k8s()
