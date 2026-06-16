import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from tools.tavily_tool import tavily_search
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Travel Planner Hotel Service")

class HotelRequest(BaseModel):
    query: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/hotel")
def get_hotels(request: HotelRequest):
    try:
        search_query = f"Best hotels for {request.query}"
        results = tavily_search(search_query)
        return {"hotel_results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
