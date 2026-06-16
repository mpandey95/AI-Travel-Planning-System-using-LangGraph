# 🔒 Authentication Service (auth-service)

This microservice manages user authentication, registration queries, and role verification for the AI Travel Planning System.

---

## ⚙️ Specifications

- **Default Port**: `8001`
- **Framework**: FastAPI / Uvicorn
- **Database Connection**: PostgreSQL (via `DATABASE_URL`)

---

## 📡 Endpoints

### `GET /health`
Returns the operational status of the service.
- **Response**: `{"status": "healthy"}`

### `POST /login`
Verifies user credentials.
- **Request Body**:
  ```json
  {
    "username": "mpandey95",
    "password": "user123"
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "authenticated": true,
    "username": "mpandey95",
    "role": "user"
  }
  ```

### `GET /users`
Retrieves a list of all registered users and their privileges (admin only).
- **Response**: `[{"username": "admin", "role": "admin"}]`
