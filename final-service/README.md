# 🧠 Final response Service (final-service)

This microservice compiles all structured outputs (flight matches, hotel choices, and itineraries) and formats them into the final markdown payload.

---

## ⚙️ Specifications

- **Default Port**: `8006`
- **Framework**: FastAPI / Uvicorn
- **Integrations**: Groq (Llama 3.3 70B) or OpenAI (GPT-4o-mini)

---

## 📡 Endpoints

### `GET /health`
Returns the status of the service.

### `POST /final`
Aggregates travel resources into a unified Markdown payload.
- **Request Body**:
  ```json
  {
    "flight_results": "...",
    "hotel_results": "...",
    "itinerary": "..."
  }
  ```
- **Response**:
  ```json
  {
    "final_response": "Here is your completed trip package:\n..."
  }
  ```
