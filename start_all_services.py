#!/usr/bin/env python3
"""
Launcher script to run all AI Travel Planner microservices.
Can run either via Docker Compose or locally using Python subprocesses.
"""

import os
import sys
import subprocess
import time
import threading
import signal
from dotenv import load_dotenv

# Load root .env
load_dotenv()

# Services configuration for local run
SERVICES = {
    "auth-service": {
        "dir": "auth-service",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--port", "8001", "--host", "0.0.0.0"],
        "env": {}
    },
    "flight-service": {
        "dir": "flight-service",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--port", "8003", "--host", "0.0.0.0"],
        "env": {}
    },
    "hotel-service": {
        "dir": "hotel-service",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--port", "8004", "--host", "0.0.0.0"],
        "env": {}
    },
    "itinerary-service": {
        "dir": "itinerary-service",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--port", "8005", "--host", "0.0.0.0"],
        "env": {}
    },
    "final-service": {
        "dir": "final-service",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--port", "8006", "--host", "0.0.0.0"],
        "env": {}
    },
    "backend-service": {
        "dir": "backend-service",
        "cmd": [sys.executable, "-m", "uvicorn", "main:app", "--port", "8002", "--host", "0.0.0.0"],
        "env": {
            "FLIGHT_SERVICE_URL": "http://localhost:8003",
            "HOTEL_SERVICE_URL": "http://localhost:8004",
            "ITINERARY_SERVICE_URL": "http://localhost:8005",
            "FINAL_SERVICE_URL": "http://localhost:8006"
        }
    },
    "frontend-service": {
        "dir": "frontend-service",
        "cmd": ["streamlit", "run", "app.py", "--server.port", "8505", "--server.address", "0.0.0.0"],
        "env": {
            "AUTH_SERVICE_URL": "http://localhost:8001",
            "BACKEND_SERVICE_URL": "http://localhost:8002"
        }
    }
}

running_processes = []
shutdown_event = threading.Event()

def log_streamer(service_name, stream, color_code):
    """Reads stream line-by-line and prints with colored service prefix."""
    reset_code = "\033[0m"
    for line in iter(stream.readline, ""):
        if shutdown_event.is_set():
            break
        print(f"{color_code}[{service_name}]{reset_code} {line.strip()}")

def check_docker_daemon():
    """Checks if Docker daemon is running."""
    try:
        subprocess.run(["docker", "info"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return True
    except Exception:
        return False

def run_via_docker():
    """Runs all setups via Docker Compose."""
    print("🐳 Docker daemon detected! Spinning up services via Docker Compose...")
    try:
        proc = subprocess.Popen(["docker-compose", "up", "--build"])
        running_processes.append(proc)
        proc.wait()
    except KeyboardInterrupt:
        print("\nStopping Docker containers...")
        subprocess.run(["docker-compose", "down"])

def run_locally():
    """Runs all setups locally as subprocesses."""
    print("💻 Docker daemon not found or inactive. Running services locally as subprocesses...")
    
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("❌ Error: DATABASE_URL is not set in your .env file.")
        print("Please configure DATABASE_URL to point to a valid PostgreSQL instance before running.")
        sys.exit(1)
        
    print(f"Connecting to database configured at: {db_url}")

    colors = [
        "\033[94m", # Blue
        "\033[92m", # Green
        "\033[93m", # Yellow
        "\033[95m", # Magenta
        "\033[96m", # Cyan
        "\033[33m", # Brown/Orange
        "\033[91m"  # Red
    ]

    for idx, (name, config) in enumerate(SERVICES.items()):
        color = colors[idx % len(colors)]
        print(f"🚀 Starting service: {name}...")
        
        env = os.environ.copy()
        for k, v in config["env"].items():
            env[k] = v
        env["PYTHONPATH"] = os.path.abspath(config["dir"])
            
        try:
            proc = subprocess.Popen(
                config["cmd"],
                cwd=config["dir"],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            running_processes.append(proc)
            
            t = threading.Thread(target=log_streamer, args=(name, proc.stdout, color), daemon=True)
            t.start()
            
            time.sleep(1)
        except Exception as e:
            print(f"❌ Failed to start service {name}: {e}")
            cleanup_local_processes()
            sys.exit(1)

    print("\n🎉 All services started successfully!")
    print("Streamlit Frontend: http://localhost:8505")
    print("Press Ctrl+C to terminate all services.\n")

    try:
        while True:
            time.sleep(1)
            for proc in running_processes:
                if proc.poll() is not None:
                    print(f"⚠️ Process {proc.pid} terminated with exit code {proc.returncode}.")
                    raise KeyboardInterrupt
    except KeyboardInterrupt:
        cleanup_local_processes()

def cleanup_local_processes():
    """Terminates all spawned local service subprocesses."""
    print("\nStopping all services...")
    shutdown_event.set()
    for proc in running_processes:
        if proc.poll() is None:
            try:
                if os.name == 'nt':
                    proc.terminate()
                else:
                    os.kill(proc.pid, signal.SIGTERM)
            except Exception:
                pass
                
    time.sleep(2)
    
    for proc in running_processes:
        if proc.poll() is None:
            try:
                proc.kill()
            except Exception:
                pass
    print("👋 All services stopped cleanly.")

def main():
    sys.stdout.reconfigure(line_buffering=True)
    
    if check_docker_daemon():
        print("Docker daemon is active.")
        print("1. Run via Docker Compose (Recommended)")
        print("2. Run locally using subprocesses")
        choice = input("Enter choice (1 or 2): ").strip()
        if choice == "2":
            run_locally()
        else:
            run_via_docker()
    else:
        run_locally()

if __name__ == "__main__":
    main()
