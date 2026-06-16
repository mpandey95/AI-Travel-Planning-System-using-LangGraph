#!/usr/bin/env python3
"""
Utility script to stop and clean up the Docker Compose deployment.
"""

import subprocess
import shutil

def check_command(cmd):
    return shutil.which(cmd) is not None

def stop_deployment():
    if not check_command("docker") or not check_command("docker-compose"):
        print("❌ Error: Docker or Docker Compose is not installed or not running.")
        return

    print("🛑 Stopping all containers and cleaning up networks...")
    try:
        # Stop and remove containers, networks, and orphan containers
        subprocess.run(["docker-compose", "down", "--remove-orphans"], check=True)
        print("\n✅ Deployment stopped cleanly!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to stop deployment: {e}")

if __name__ == "__main__":
    stop_deployment()
