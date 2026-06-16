# AI Travel Planning System using LangGraph

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![LangGraph](https://img.shields.io/badge/LangGraph-%23E3F2FD.svg?style=for-the-badge&logo=langchain&logoColor=black) ![Streamlit](https://img.shields.io/badge/Streamlit-%23FF4B4B.svg?style=for-the-badge&logo=streamlit&logoColor=white) ![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)

---

**A robust, production-ready Multi-Agent AI Travel Planning System built using LangGraph, LangChain, Streamlit, and PostgreSQL.** 

The system orchestrates 4 specialized AI agents working in a coordinated state machine to automatically plan complete, budget-aligned, and structured itineraries including real-time flight and hotel lookups.

---

## 🎯 Use Case

### Problem Statement
Planning a detailed trip manually involves browsing multiple web services for flight schedules, comparing hotel rates, balancing budgets, and mapping out logical daily activities. This manual coordination is time-consuming, fragmented, and cognitively exhausting.

### The Solution — Microservices Multi-Agent Architecture
This system is architected as a distributed microservice framework. The core LangGraph state machine orchestrates specialized microservices executing agent and core platform logic:

| Microservice | Port | Role | Core Integration / APIs |
| :--- | :--- | :--- | :--- |
| **`auth-service`** | `8001` | Handles user authentication and roles | PostgreSQL / psycopg |
| **`backend-service`** | `8002` | LangGraph orchestrator, manages memory checkpointer | LangGraph State Machine / REST |
| **`flight-service`** | `8003` | Searches, filters, and matches flights | AviationStack API / Tavily Search |
| **`hotel-service`** | `8004` | Finds, compares, and selects accommodations | Tavily Search / Web Scraping |
| **`itinerary-service`** | `8005` | Generates detailed daily sightseeing plans | Llama 3.3 70B / LangChain |
| **`final-service`** | `8006` | Aggregates itinerary data and formats response | Llama 3.3 70B / LangChain |
| **`frontend-service`** | `8505` | Streamlit Web interface with premium card elements | Streamlit / Requests / HTML |
| **`db` (Postgres)** | `5433` | Database store for session save-points & users | PostgreSQL 15 |

## Minimum Requirements

To build and execute this project, the following minimum requirements must be met:

### 💻 System & Software

| Requirement | Minimum Version | Notes |
| :--- | :--- | :--- |
| **Docker & Compose** | Docker v20.10+ / Compose v2.0+ | **Recommended** deployment method to handle database and application services |
| **Python** | `3.11+` | Core application language (only required if running locally or using dev scripts) |
| **PostgreSQL** | `v15` (Alpine default) | Database backend for memory save-points (local or containerized) |
| **kubectl** | `>= v1.28` | Kubernetes CLI (required for Option B) |
| **kind** | `>= v0.20` | Kubernetes-in-Docker tool for local cluster setup (required for Option B) |
| **Hardware Footprint**| 1 Cores / 1GB RAM / 500MB Disk | Minimal footprint because LLM inference is offloaded to Groq API |

### 🔑 External APIs & Credentials

| Provider | Service | Required Env Key | Purpose |
| :--- | :--- | :--- | :--- |
| **Groq Console** | [console.groq.com](https://console.groq.com) | `GROQ_API_KEY` | High-speed LLM inference (Llama 3.3 70B) |
| **Tavily AI** | [tavily.com](https://tavily.com) | `TAVILY_API_KEY` | Real-time web search for hotels and sightseeing |
| **AviationStack** | [aviationstack.com](https://aviationstack.com) | `AVIATIONSTACK_API_KEY` | Flight schedules lookup API |

#### 📋 How to Obtain API Keys:
1. **Groq API Key**:
   - Visit [console.groq.com](https://console.groq.com) and sign up.
   - Go to **API Keys** on the left menu.
   - Click **Create API Key**, specify a name, and copy the generated key.
2. **Tavily Search API Key**:
   - Visit [tavily.com](https://tavily.com) and sign up for a free developer account.
   - Copy the API key from your account dashboard.
3. **AviationStack API Key**:
   - Visit [aviationstack.com](https://aviationstack.com) and sign up for the **Free Tier** plan.
   - Copy the **API Access Key** shown on your main dashboard page.

### 🌐 Network Ports

Ensure the following ports on the host machine are free before starting the deployments:

| Port | Service | Default Mapping (Host -> Container) | Protocol |
| :--- | :--- | :--- | :--- |
| **8505** | Streamlit Frontend Web App | `8505:8501` | TCP / HTTP |
| **5433** | PostgreSQL Database | `5433:5432` | TCP / PostgreSQL |

---

## Quick Start

### Prerequisites

1. **Clone and navigate to the repository:**
   ```bash
   git clone https://github.com/mpandey95/AI-Travel-Planning-System-using-LangGraph.git
   cd AI-Travel-Planning-System-using-LangGraph
   ```

2. **Configure API credentials in `.env` file:**
   Create a `.env` file in the root directory:
   ```bash
   cat > .env << EOF
   GROQ_API_KEY=your_groq_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here
   AVIATIONSTACK_API_KEY=your_aviationstack_api_key_here
   DATABASE_URL=postgresql://postgres:postgres@localhost:5433/langgraph_memory_demo
   EOF
   ```

---

### Choose Your Deployment Option

Deploy the full multi-agent application stack in one go using either Docker Compose or Kubernetes.

#### 🐳 Option 1: Docker Compose Deployment (Recommended for Local Dev)
Docker Compose automatically builds and launches the database and all 7 microservices.

*   **Deploy and Start**:
    ```bash
    docker-compose up --build -d
    ```
    *(Alternatively, run `python3 start_all_services.py` to auto-detect and start Compose)*
*   **Access the Web App**: Open **[http://localhost:8505](http://localhost:8505)**
*   **Credentials (Seeded in DB)**:
    *   **User**: `mpandey95` | **Password**: `user123` *(Regular user)*
    *   **User**: `admin` | **Password**: `admin123` *(Admin dashboard access)*

#### ☸️ Option 2: Unified Kubernetes Deployment (Local kind Cluster)
Deploys all microservices inside your local Kubernetes context using optimized parallel building and side-loading.

*   **Deploy (Fast Run)**: Build all 7 microservices in parallel, load them directly into the `kind` cluster (`cwvj-k8s`), update manifests, and rollout-restart deployments in one command (~10 seconds total):
    ```bash
    python3 deploy_to_kubernetes.py
    ```
*   **Port Forwarding**: Forward the frontend Streamlit service to your host:
    ```bash
    kubectl port-forward svc/frontend 8505:8505
    ```
*   **Access the Web App**: Open **[http://localhost:8505](http://localhost:8505)**

#### ☁️ Option 3: GCP Serverless Deployment (Cloud Run & GCE VM Database)
Provisions regional VPC networking, a Serverless VPC Access connector, a private GCE VM instance running PostgreSQL database (with seeded data), and deploys the 7 microservices serverless to Cloud Run.

##### 📋 Prerequisites
1. **Google Cloud SDK**: Install the [gcloud CLI](https://cloud.google.com/sdk/docs/install) and authenticate:
   ```bash
   gcloud auth login
   gcloud auth application-default login
   ```
2. **Terraform**: Ensure `terraform` is installed (`brew install terraform` on macOS or similar).
3. **Docker**: The Docker daemon must be running locally to build and push container images.
4. **Permissions**: The authenticated GCP account must have `Editor` or `Owner` privileges on the target project.

##### 🚀 Deployment Steps
1. Make sure you have created your `.env` file in the project root with the required keys (`GROQ_API_KEY`, `TAVILY_API_KEY`, and `AVIATIONSTACK_API_KEY`). The deployment script automatically reads these keys and configures them as environment variables inside the Cloud Run services.
2. Run the master deployment script to build the microservices (under the target `linux/amd64` architecture) and apply the Terraform configurations:
   ```bash
   python3 gcp/deploy_gcp.py --project-id YOUR_GCP_PROJECT_ID --region asia-south1
   ```
   *Note: If `--region` is omitted, it defaults to `asia-south1`.*
3. Wait for the pipeline to finish (~10-12 minutes). It will set up the VPC, Cloud Router, Cloud NAT, and Private PostgreSQL database VM, build/push the 7 images in parallel, and provision the serverless Cloud Run endpoints.
4. **Access the Web App**: The script will print the live Streamlit URL at the end of the execution (e.g. `https://travel-planner-frontend-xxxxxx.a.run.app`).

##### 🛑 Teardown Steps
To destroy all provisioned GCP network, compute, database, and serverless resources and avoid ongoing costs:
```bash
python3 gcp/destroy_gcp.py --project-id YOUR_GCP_PROJECT_ID
```

#### What Gets Deployed (All in One Step)
- **For Kubernetes Deployment:**
  1. ✅ **Step 1:** Generate K8s secrets and configmaps from `.env` keys
  2. ✅ **Step 2:** Concurrently build Docker images for all 7 microservices (in parallel threads)
  3. ✅ **Step 3:** Side-load Docker images directly to local `kind` cluster
  4. ✅ **Step 4:** Apply all K8s manifests under `k8s/` and trigger rollout restarts
- **For GCP Deployment:**
  1. ✅ **Step 1:** Enable GCP Service APIs (Artifact Registry, Cloud Run, VPC Access, Compute Engine)
  2. ✅ **Step 2:** Create Artifact Registry repository if not exists and authenticate Docker
  3. ✅ **Step 3:** Concurrently build all 7 service images locally in parallel and push them to Artifact Registry
  4. ✅ **Step 4:** Dynamically generate variables and invoke Terraform `init` and `apply`
  5. ✅ **Step 5:** Provision VPC, private DB Subnet, VM Database (with PostgreSQL Docker initialization and table/data seeding), and Serverless VPC Connector
  6. ✅ **Step 6:** Deploy the 7 serverless Cloud Run services connected to the private DB via the VPC Connector

---

### Destroy & Teardown

To cleanly remove all deployed components and release network ports:

#### For Docker Compose
```bash
python3 stop_docker_compose.py
```
This stops and removes all containers, networks, and orphaned resources.

#### For Kubernetes
```bash
python3 stop_kubernetes.py
```
This deletes all Kubernetes deployments, services, secrets, and configmaps, and automatically terminates active port-forwarding processes on the host.

#### For GCP (Cloud Run & VM Database)
```bash
python3 gcp/destroy_gcp.py --project-id YOUR_GCP_PROJECT_ID
```
This runs `terraform destroy` to tear down all provisioned GCP network, compute, database, and serverless resources, and deletes the Artifact Registry repository.

---

## Tech Stack
- **State Machine & Orchestrator:** LangGraph
- **LLM Integration:** LangChain & Groq (Llama 3.3 70B)
- **User Interface:** Streamlit (HTML/CSS card elements)
- **External Search APIs:** Tavily Search & AviationStack API
- **Containerization:** Docker & Docker Compose
- **Kubernetes Platform:** kind (Kubernetes in Docker) & kubectl
- **Database Store:** PostgreSQL (persistent memory checkpointer)

---

## Project Structure
```text
.
├── auth-service/                  # User authentication service (FastAPI)
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── backend-service/               # Core orchestrator and state machine (FastAPI)
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── flight-service/                # Flight lookup API integration service
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── hotel-service/                 # Hotel search service
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── itinerary-service/             # Daily itinerary planner service
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── final-service/                 # Aggregator and formatter service
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── frontend-service/              # Streamlit Web interface UI
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
│
├── k8s/                           # Kubernetes Deployment Manifests
│   ├── secrets.yaml               # Opaque Secrets (Tavily, Groq, AviationStack keys)
│   ├── configmap.yaml             # ConfigMaps (Service endpoints, Database URLs)
│   ├── db.yaml                    # PostgreSQL Deployment & Service
│   ├── auth.yaml                  # Auth service Deployment & Service
│   ├── backend.yaml               # Backend service Deployment & Service
│   ├── flight.yaml                # Flight service Deployment & Service
│   ├── hotel.yaml                 # Hotel service Deployment & Service
│   ├── itinerary.yaml             # Itinerary service Deployment & Service
│   ├── final.yaml                 # Final service Deployment & Service
│   └── frontend.yaml              # Frontend Web UI Deployment & Service
│
├── gcp/                           # GCP Cloud Run & VM Database deployment
│   ├── terraform/                 # Terraform configuration manifests
│   │   ├── provider.tf            # Google Cloud Platform provider definitions
│   │   ├── variables.tf           # Configuration variables (DB password, API Keys)
│   │   ├── vpc.tf                 # Network and Serverless VPC Access connector
│   │   ├── database.tf            # Secure private PostgreSQL database VM and firewalls
│   │   ├── cloud_run.tf           # Serverless Cloud Run service configurations
│   │   └── outputs.tf             # Output variables (public Streamlit web URL)
│   ├── deploy_gcp.py              # ⭐ One-Click master Python deploy script
│   └── destroy_gcp.py             # Teardown script for all GCP resources
│
├── deploy_interactive_helper.py   # Interactive Docker/Kubernetes deployment script
├── deploy_to_kubernetes.py        # ⭐ Fast, non-interactive parallel K8s deploy script
├── stop_docker_compose.py         # Docker Compose cleanup script
├── stop_kubernetes.py             # ⭐ Kubernetes cleanup and port-forwarding killer
├── start_all_services.py          # Combined subprocess/docker-compose launcher
├── docker-compose.yml             # Local Docker Compose manifest
├── requirements.txt               # Main project Python dependencies
└── README.md                      # This file
```

---

## Testing & Troubleshooting

### Infrastructure Verification
To verify your running deployment:
1. Ensure all pods are running successfully:
   ```bash
   kubectl get pods -o wide
   ```
2. Verify services are listening on their corresponding ClusterIPs:
   ```bash
   kubectl get svc
   ```
3. Check internal microservices connectivity by executing health probes:
   ```bash
   kubectl exec deployment/frontend -- python3 -c "import urllib.request, json; print(json.loads(urllib.request.urlopen('http://auth:8001/health').read().decode('utf-8')))"
   ```

### Common Issues

| Issue | Solution |
| :--- | :--- |
| **Docker connection error** | Ensure Docker Desktop is active on the host (`open -a Docker`). |
| **Port 8505 / 5433 already in use** | Find the conflicting process (`lsof -i :8505`) and terminate it, or run `python3 stop_docker_compose.py` / `python3 stop_kubernetes.py` to clear old sessions. |
| **Kubernetes connection refused** | Ensure your current context matches your local cluster (`kubectl config use-context kind-cwvj-k8s`). |
| **Web App not loading after K8s deploy** | Ensure port forwarding is active: `kubectl port-forward svc/frontend 8505:8505 --address 0.0.0.0`. |
| **Invalid Credentials error on login** | Verify the Postgres container has successfully seeded the database and that `DATABASE_URL` matches configmap configurations. |

---

## Deployment Checklist

- [ ] **Docker & local daemon running**
- [ ] **Valid API keys present in `.env`**
- [ ] **Microservices build successfully without errors**
- [ ] **Database schema and seeded users created**
- [ ] **Kubernetes services exposing correct ports internally**
- [ ] **Port forward active on port 8505**
- [ ] **Successful page load and user login**

---

## Typical Deployment Time

| Method | Component | Time | Notes |
| :--- | :--- | :--- | :--- |
| **Docker Compose** | Build and Up | 10-15s | Sequential building (longer if cache is cold) |
| **Kubernetes (kind)** | Manifest generation | < 1s | Auto-generates files in `k8s/` |
| **Kubernetes (kind)** | Parallel Docker builds | 2-8s | ThreadPoolExecutor parallelized builds |
| **Kubernetes (kind)** | kind image loading | < 1s | Loads images concurrently directly into kind node |
| **Kubernetes (kind)** | Apply and Rollout restart | 1-2s | Restarts pods immediately |
| | **TOTAL (K8s Fast Deploy)** | **~7-12s** | **Fully automated, non-interactive pipeline** |

---

## 💬 Example Prompt
```
Plan a complete 7 days Japan trip including flights, hotels and sightseeing under 2 lakhs.
```

---

## 🔄 Project Workflow & Architecture

The application implements a directed graph state machine using LangGraph to coordinate the planning flow:

```mermaid
graph TD
    User([User Prompt]) --> Streamlit[frontend-service :8505]
    Streamlit --> Orchestrator[backend-service :8002]
    
    subgraph Microservice Agent Pipeline
        Orchestrator -->|POST /flight| FlightService[flight-service :8003]
        Orchestrator -->|POST /hotel| HotelService[hotel-service :8004]
        Orchestrator -->|POST /itinerary| ItineraryService[itinerary-service :8005]
        Orchestrator -->|POST /final| FinalService[final-service :8006]
    end
    
    subgraph Authentication
        Streamlit -->|POST /login| AuthService[auth-service :8001]
    end
    
    subgraph Persistent Storage
        Orchestrator <--> Postgres[(PostgreSQL DB :5433)]
        AuthService <--> Postgres
    end
    
    Orchestrator --> Streamlit
    Streamlit --> Output([Rendered Premium UI])
```

1. **Flight Search Agent**: Searches real-time flights via AviationStack.
2. **Hotel Search Agent**: Finds accommodation options based on location and budget via Tavily.
3. **Itinerary Planning Agent**: Creates day-by-day plans, maps routing, and includes sights.
4. **Final Response Agent**: Formats the compiled travel plans into a clean, markdown-friendly payload.
5. **PostgreSQL Checkpointer**: Persists the session graphs for short-term and long-term memory.

---

## 👤 Author

**Manish Pandey** — Senior DevOps/Platform Engineer

### 🛠️ Technology Stack
#### ☁️ Cloud & Platforms
![GCP](https://img.shields.io/badge/GCP-Expert-blue?style=flat-square&logo=google-cloud)
![AWS](https://img.shields.io/badge/AWS-Expert-FF9900?style=flat-square&logo=amazon-aws)

#### ⚙️ Platform & DevOps
![Kubernetes](https://img.shields.io/badge/Kubernetes-Expert-blue?style=flat-square&logo=kubernetes)
![Docker](https://img.shields.io/badge/Docker-Expert-2496ED?style=flat-square&logo=docker)
![Terraform](https://img.shields.io/badge/Terraform-Advanced-7B42BC?style=flat-square&logo=terraform)
![Helm](https://img.shields.io/badge/Helm-Advanced-0F1689?style=flat-square&logo=helm)
![Ansible](https://img.shields.io/badge/Ansible-Expert-EE0000?style=flat-square&logo=ansible)
![CI/CD](https://img.shields.io/badge/CI%2FCD-Expert-green?style=flat-square&logo=github-actions)

#### 🔐 Security & Ops
![IAM](https://img.shields.io/badge/IAM-Expert-red?style=flat-square)
![Networking](https://img.shields.io/badge/Networking-Advanced-blue?style=flat-square)
![Monitoring](https://img.shields.io/badge/Monitoring%20%26%20Logging-Expert-green?style=flat-square&logo=grafana)
![Secrets Management](https://img.shields.io/badge/Secrets%20Mgmt-Advanced-yellow?style=flat-square&logo=vault)

#### 🧑💻 Programming
![Python](https://img.shields.io/badge/Python-Advanced-3776AB?style=flat-square&logo=python)
![Bash](https://img.shields.io/badge/Bash-Advanced-4EAA25?style=flat-square&logo=gnu-bash)
![YAML](https://img.shields.io/badge/YAML-Advanced-CB171E?style=flat-square)

#### 💾 Database
![SQL](https://img.shields.io/badge/SQL-Advanced-CC2927?style=flat-square&logo=mysql)
![MongoDB](https://img.shields.io/badge/MongoDB-Advanced-13AA52?style=flat-square&logo=mongodb)

### Connect With Me
- **GitHub:** [@mpandey95](https://github.com/mpandey95)
- **LinkedIn:** [manish-pandey95](https://linkedin.com/in/manish-pandey95)
- **Email:** <mnshkmrpnd@gmail.com>

### License
See **LICENSE** | Support: [GitHub](https://github.com/mpandey95) • [LinkedIn](https://linkedin.com/in/manish-pandey95)
