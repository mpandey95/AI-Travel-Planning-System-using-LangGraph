# 🧠 Backend Orchestration Service (backend-service)

This is the central orchestrator of the travel planner. It manages the LangGraph state machine, database persistence, and coordinates execution among agent microservices.

---

## ⚙️ Specifications

- **Default Port**: `8002`
- **Framework**: FastAPI / Uvicorn / LangGraph
- **Database Connection**: PostgreSQL (saves state checkpoints using `PostgresSaver`)

---

## 🔗 Microservice Routing
The orchestrator delegates agent logic to external microservices using the following endpoints:
* **Flight Agent**: `POST ${FLIGHT_SERVICE_URL}/flight`
* **Hotel Agent**: `POST ${HOTEL_SERVICE_URL}/hotel`
* **Itinerary Agent**: `POST ${ITINERARY_SERVICE_URL}/itinerary`
* **Final response Agent**: `POST ${FINAL_SERVICE_URL}/final`

---

## 📡 Endpoints

### `GET /health`
Returns the status of the orchestrator.

### `POST /plan`
Initiates a new planning graph run or resumes a checkpoint session, returning a chunked NDJSON stream of updates.
- **Request Body**:
  ```json
  {
    "query": "7-day trip to Tokyo",
    "thread_id": "mpandey95"
  }
  ```
- **Response**: Chunked updates containing node updates:
  ```json
  {"node": "flight_agent", "update": {"flight_results": "..."}}
  ```
