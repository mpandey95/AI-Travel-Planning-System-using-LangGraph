#!/usr/bin/env python3
"""
Utility script to stop and clean up all Kubernetes deployments.
"""

import subprocess
import shutil
import os
import signal

def check_command(cmd):
    return shutil.which(cmd) is not None

def stop_k8s_deployment():
    if not check_command("kubectl"):
        print("❌ Error: kubectl is not installed or not in your PATH.")
        return

    print("🛑 Deleting Kubernetes resources from manifests...")
    k8s_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "k8s")
    
    if not os.path.exists(k8s_dir):
        print(f"❌ Error: {k8s_dir} directory does not exist.")
        return

    try:
        subprocess.run(["kubectl", "delete", "-f", k8s_dir], check=True)
        print("✅ Manifests deleted from Kubernetes cluster!")
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Warning: Kubernetes delete command returned non-zero exit code: {e}")

    # Clean up local port-forwarding processes
    print("🧹 Cleaning up active local port-forwarding processes...")
    try:
        # Find pids of kubectl port-forward
        ps_output = subprocess.check_output(["ps", "aux"]).decode("utf-8")
        for line in ps_output.splitlines():
            if "kubectl port-forward" in line and "grep" not in line:
                parts = line.split()
                if len(parts) > 1:
                    pid = int(parts[1])
                    print(f"💀 Killing port-forward process (PID: {pid})...")
                    try:
                        os.kill(pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
        print("✅ Port-forwarding cleanup complete!")
    except Exception as e:
        print(f"⚠️ Could not cleanup port-forwarding processes: {e}")

if __name__ == "__main__":
    stop_k8s_deployment()
