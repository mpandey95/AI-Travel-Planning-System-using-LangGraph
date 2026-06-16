import os
import time
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is missing.")

app = FastAPI(title="Travel Planner Auth Service")

# Wait for PostgreSQL database container to be ready and initialize
_conn = None
for i in range(10):
    try:
        _conn = psycopg.connect(DATABASE_URL, autocommit=True)
        break
    except Exception as e:
        print(f"Waiting for database... Attempt {i+1}/10. Error: {e}")
        time.sleep(2)

if not _conn:
    raise RuntimeError(f"Could not connect to PostgreSQL database at {DATABASE_URL}")

# Initialize users table on startup
with _conn.cursor() as cur:
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username VARCHAR(50) PRIMARY KEY,
        password VARCHAR(100) NOT NULL,
        role VARCHAR(20) NOT NULL
    );
    """)
    cur.execute("SELECT COUNT(*) FROM users;")
    if cur.fetchone()[0] == 0:
        cur.execute("""
        INSERT INTO users (username, password, role) 
        VALUES 
            ('admin', 'admin123', 'admin'),
            ('mpandey95', 'user123', 'user');
        """)

class LoginRequest(BaseModel):
    username: str
    password: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/login")
def login(request: LoginRequest):
    try:
        with _conn.cursor() as cur:
            cur.execute(
                "SELECT role FROM users WHERE username = %s AND password = %s;",
                (request.username, request.password)
            )
            row = cur.fetchone()
            if row:
                return {
                    "authenticated": True,
                    "username": request.username,
                    "role": row[0]
                }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during authentication: {str(e)}"
        )
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password"
    )

@app.get("/users")
def get_users():
    try:
        with _conn.cursor() as cur:
            cur.execute("SELECT username, role FROM users ORDER BY username;")
            rows = cur.fetchall()
            return [{"username": row[0], "role": row[1]} for row in rows]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error retrieving users: {str(e)}"
        )
