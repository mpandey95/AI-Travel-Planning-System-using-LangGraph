# 🗓️ Itinerary Planning Service (itinerary-service)

This microservice acts as an expert travel planner. It compiles flight data, hotel availability, and sightseeing information into a day-by-day itinerary structure.

---

## ⚙️ Specifications

- **Default Port**: `8005`
- **Framework**: FastAPI / Uvicorn
- **Integrations**: Groq (Llama 3.3 70B) or OpenAI (GPT-4o-mini)

---

## 📡 Endpoints

### `GET /health`
Returns the status of the service.

### `POST /itinerary`
Generates a structured daily schedule.
- **Request Body**:
  ```json
  {
    "user_query": "7 days in Paris",
    "flight_results": "...",
    "hotel_results": "..."
  }
  ```
- **Response**:
  ```json
  {
    "itinerary": "### Day 1: Arrive in Paris\nEnjoy a stroll along the Seine...\n### Day 2: Louvre Museum\n..."
  }
  ```
The markdown response is dynamically parsed by the Streamlit frontend.
