# ✈️ Flight Search Service (flight-service)

This microservice queries flight schedules, carriers, and status estimates.

---

## ⚙️ Specifications

- **Default Port**: `8003`
- **Framework**: FastAPI / Uvicorn
- **Integrations**: AviationStack API / Tavily Web Search

---

## 💡 Search Strategy
1. The service searches your query for 3-letter IATA airport codes (e.g. `CDG`, `HND`).
2. If found, it calls the AviationStack API with specific filters.
3. If no IATA codes are found or the API limit is reached, it triggers a **web search fallback** via Tavily to query current schedules and rates contextualized to your query.

---

## 📡 Endpoints

### `GET /health`
Returns the status of the service.

### `POST /flight`
Returns flight estimates.
- **Request Body**:
  ```json
  {
    "query": "flights from CDG to HND"
  }
  ```
- **Response**:
  ```json
  {
    "flight_results": "Flight: Air France #609\nDeparture: CDG\nArrival: HND\nStatus: scheduled\n..."
  }
  ```
Prefixes and metadata are parsed cleanly by the Streamlit frontend.
