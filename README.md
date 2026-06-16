# AI Travel Planning System using LangGraph

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![LangGraph](https://img.shields.io/badge/LangGraph-%23E3F2FD.svg?style=for-the-badge&logo=langchain&logoColor=black) ![Streamlit](https://img.shields.io/badge/Streamlit-%23FF4B4B.svg?style=for-the-badge&logo=streamlit&logoColor=white) ![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)

---

**A robust, production-ready Multi-Agent AI Travel Planning System built using LangGraph, LangChain, Streamlit, and PostgreSQL.** 

The system orchestrates 4 specialized AI agents working in a coordinated state machine to automatically plan complete, budget-aligned, and structured itineraries including real-time flight and hotel lookups.

---

## 🎯 Use Case

### Problem Statement
Planning a detailed trip manually involves browsing multiple web services for flight schedules, comparing hotel rates, balancing budgets, and mapping out logical daily activities. This manual coordination is time-consuming, fragmented, and cognitively exhausting.

### The Solution — Multi-Agent AI Orchestration
This system automates the planning pipeline by orchestrating specialized AI agents. Each agent handles a single domain, sharing a persistent state and database memory to compile a comprehensive, budget-conscious travel plan:

| Agent / Component | Role | Core Integration / APIs | Visibility |
| :--- | :--- | :--- | :--- |
| **Flight Agent** | Searches, filters, and matches flights | AviationStack API / Tavily Search | Private (VPC / System Internal) |
| **Hotel Agent** | Finds, compares, and selects accommodations | Tavily Search / Web Scraping | Private (VPC / System Internal) |
| **Itinerary Agent** | Generates detailed daily sightseeing plans | Tavily Search / Llama 3.3 70B | Private (VPC / System Internal) |
| **Final Agent** | Aggregates all data and formats response | Llama 3.3 70B | Public (Output Interface) |
| **Memory Store** | Retains chat history and session states | PostgreSQL / PostgresSaver | Local / Containerized DB |

---

## 🏗️ Minimum Requirements

### 💻 System & Software

| Requirement | Minimum Version | Notes |
| :--- | :--- | :--- |
| **Docker & Compose** | Docker v20.10+ / Compose v2.0+ | **Recommended** deployment method to handle database and application services |
| **Python** | `3.11+` | Core application language (only required if running locally without Docker) |
| **PostgreSQL** | `v15` (Alpine default) | Database backend for memory save-points (local or containerized) |
| **Hardware Footprint**| 1 Cores / 1GB RAM / 500MB Disk | Minimal footprint because LLM inference is offloaded to Groq API |

### 🔑 External APIs & Credentials

| Provider | Service | Required Env Key | Purpose |
| :--- | :--- | :--- | :--- |
| **Groq Console** | [console.groq.com](https://console.groq.com) | `GROQ_API_KEY` | High-speed LLM inference (Llama 3.3 70B) |
| **Tavily AI** | [tavily.com](https://tavily.com) | `TAVILY_API_KEY` | Real-time web search for hotels and sightseeing |
| **AviationStack** | [aviationstack.com](https://aviationstack.com) | `AVIATIONSTACK_API_KEY` | Flight schedules lookup API |

### 🌐 Network Ports

Ensure the following ports on the host machine are free before starting the containers:

| Port | Service | Default Mapping (Host -> Container) | Protocol |
| :--- | :--- | :--- | :--- |
| **8505** | Streamlit Frontend Web App | `8505:8501` | TCP / HTTP |
| **5433** | PostgreSQL Database | `5433:5432` | TCP / PostgreSQL |

---

## 🚀 Quick Start with Docker (Recommended)

To deploy the application as a containerized stack using Docker and Docker Compose, follow the steps below:

### Step 1: Set Up the `.env` File
Create a `.env` file in the root of the project directory and add your API credentials:
```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
```

> [!NOTE]
> When running with Docker Compose, database connections are managed automatically. The `docker-compose.yml` configures `DATABASE_URL` as `postgresql://postgres:postgres@db:5432/langgraph_memory_demo` to link the Streamlit application container with the PostgreSQL container.

### Step 2: Build and Run the Containers
Start the multi-container stack in detached mode:
```bash
docker-compose up --build -d
```
This command builds the Streamlit application, downloads the PostgreSQL Alpine database image, initializes the DB schemas, and starts both services in the background.

### Step 3: Access the Web App
Open your web browser and navigate to:
```
http://localhost:8505
```

---

## 🛠️ Alternative: Local Setup (Without Docker)

If you prefer to run the application locally outside of a container:

### Step 1: Create & Activate Python Environment
```bash
python -m venv langgraph_env3
source langgraph_env3/bin/activate  # On Linux/macOS
# OR: langgraph_env3\Scripts\activate  # On Windows
```

### Step 2: Install Dependencies
```bash
pip install langgraph langchain langchain-openai langchain-groq langchain-community langchain-tavily psycopg[binary] psycopg_pool python-dotenv tavily-python requests streamlit
pip install -U "psycopg[binary,pool]" langgraph-checkpoint-postgres
```

### Step 3: Install & Setup PostgreSQL
1. Download and install PostgreSQL: [https://www.postgresql.org/download/](https://www.postgresql.org/download/)
2. Open your local Postgres instance and create the database:
   ```sql
   CREATE DATABASE langgraph_memory_demo;
   ```

### Step 4: Configure local `.env` File
Create a `.env` file in the project folder and define `DATABASE_URL` pointing to your local Postgres instance:
```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
DATABASE_URL=postgresql://postgres:postgres@localhost:5433/langgraph_memory_demo
```

### Step 5: Run the Application Locally
* **Test in Terminal (CLI Mode)**: 
  ```bash
  python main.py
  ```
* **Run Streamlit Web Interface**: 
  ```bash
  streamlit run frontend.py
  ```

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
    User([User Prompt]) --> Streamlit[Streamlit Frontend]
    Streamlit --> Orchestrator[LangGraph Orchestrator]
    
    subgraph Multi-Agent System
        Orchestrator --> FlightAgent[Flight Search Agent]
        FlightAgent --> HotelAgent[Hotel Search Agent]
        HotelAgent --> ItineraryAgent[Itinerary Planning Agent]
        ItineraryAgent --> FinalAgent[Final Response Agent]
    end
    
    subgraph Persistent Storage
        Orchestrator <--> Postgres[(PostgresSaver Memory)]
    end
    
    FinalAgent --> Streamlit
    Streamlit --> Output([Rendered Itinerary UI])
```

1. **Flight Search Agent**: Searches real-time flights via AviationStack.
2. **Hotel Search Agent**: Finds accommodation options based on location and budget via Tavily.
3. **Itinerary Planning Agent**: Creates day-by-day plans, maps routing, and includes sights.
4. **Final Response Agent**: Formats the compiled travel plans into a clean, markdown-friendly payload.
5. **PostgreSQL Checkpointer**: Persists the session graphs for short-term and long-term memory.

---

## 👤 Author

**Manish Pandey — Senior DevOps/Platform Engineer**

### 🛠️ Technology Stack

* **☁️ Cloud & Platforms**: GCP, AWS
* **⚙️ Platform & DevOps**: Kubernetes, Docker, Terraform, Helm, Ansible, CI/CD
* **🔐 Security & Ops**: IAM, Networking, Monitoring, Secrets Management
* **🧑‍💻 Programming**: Python, Bash, YAML
* **💾 Database**: SQL, MongoDB

### 🤝 Connect With Me

* **GitHub**: [@mpandey95](https://github.com/mpandey95)
* **LinkedIn**: [manish-pandey95](https://linkedin.com/in/manish-pandey95)
* **Email**: [mnshkmrpnd@gmail.com](mailto:mnshkmrpnd@gmail.com)

### 📄 License

See [LICENSE](https://github.com/mpandey95/AI-Travel-Planning-System-using-LangGraph/blob/master/LICENSE) | Support: [GitHub](https://github.com/mpandey95) • [LinkedIn](https://linkedin.com/in/manish-pandey95)
