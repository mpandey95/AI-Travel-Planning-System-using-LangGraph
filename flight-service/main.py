import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from tools.flight_tool import search_flights
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Travel Planner Flight Service")

class FlightRequest(BaseModel):
    query: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/flight")
def get_flights(request: FlightRequest):
    try:
        results = search_flights(request.query)
        return {"flight_results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
