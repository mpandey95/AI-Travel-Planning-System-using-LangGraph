# 🏨 Hotel Search Service (hotel-service)

This microservice queries hotel listings, guest ratings, and booking URLs.

---

## ⚙️ Specifications

- **Default Port**: `8004`
- **Framework**: FastAPI / Uvicorn
- **Integrations**: Tavily Search API

---

## 📡 Endpoints

### `GET /health`
Returns the status of the service.

### `POST /hotel`
Finds suitable hotels based on destination and query context.
- **Request Body**:
  ```json
  {
    "query": "Tokyo 7 days under 2 lakhs"
  }
  ```
- **Response**:
  ```json
  {
    "hotel_results": "Title: Aman Tokyo\nURL: https://...\nContent: Luxury hotel overlooking Tokyo gardens...\n---"
  }
  ```
The results are parsed by the Streamlit frontend and rendered in visual card elements.
