import os
import time
import json
from typing import TypedDict, Annotated
import operator
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import psycopg
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver
import requests
from langchain_core.messages import (
    AnyMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
)
from dotenv import load_dotenv

load_dotenv()

FLIGHT_SERVICE_URL = os.getenv("FLIGHT_SERVICE_URL", "http://flight-service:8003")
HOTEL_SERVICE_URL = os.getenv("HOTEL_SERVICE_URL", "http://hotel-service:8004")
ITINERARY_SERVICE_URL = os.getenv("ITINERARY_SERVICE_URL", "http://itinerary-service:8005")
FINAL_SERVICE_URL = os.getenv("FINAL_SERVICE_URL", "http://final-service:8006")

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is missing.")

app = FastAPI(title="Travel Planner Backend Service")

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

checkpointer = PostgresSaver(_conn)
checkpointer.setup()

# State
class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    user_query: str
    flight_results: str
    hotel_results: str
    itinerary: str
    llm_calls: int

# Flight Agent
def flight_agent(state: TravelState):
    query = state["user_query"]
    try:
        response = requests.post(f"{FLIGHT_SERVICE_URL}/flight", json={"query": query}, timeout=60)
        response.raise_for_status()
        flight_data = response.json().get("flight_results", "")
    except Exception as e:
        flight_data = f"Error calling flight service: {str(e)}"
    
    return {
        "flight_results": flight_data,
        "messages": [
            AIMessage(content="Flight results fetched")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

# Hotel Agent
def hotel_agent(state: TravelState):
    query = state["user_query"]
    try:
        response = requests.post(f"{HOTEL_SERVICE_URL}/hotel", json={"query": query}, timeout=60)
        response.raise_for_status()
        hotel_results = response.json().get("hotel_results", "")
    except Exception as e:
        hotel_results = f"Error calling hotel service: {str(e)}"

    return {
        "hotel_results": hotel_results,
        "messages": [
            AIMessage(content="Hotel information fetched")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

# Itinerary Agent
def itinerary_agent(state: TravelState):
    try:
        payload = {
            "user_query": state["user_query"],
            "flight_results": state["flight_results"],
            "hotel_results": state["hotel_results"]
        }
        response = requests.post(f"{ITINERARY_SERVICE_URL}/itinerary", json=payload, timeout=90)
        response.raise_for_status()
        itinerary_data = response.json().get("itinerary", "")
    except Exception as e:
        itinerary_data = f"Error calling itinerary service: {str(e)}"

    return {
        "itinerary": itinerary_data,
        "messages": [
            AIMessage(content="Itinerary planner completed")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

# Final Response Agent
def final_agent(state: TravelState):
    try:
        payload = {
            "flight_results": state["flight_results"],
            "hotel_results": state["hotel_results"],
            "itinerary": state["itinerary"]
        }
        response = requests.post(f"{FINAL_SERVICE_URL}/final", json=payload, timeout=90)
        response.raise_for_status()
        final_response_data = response.json().get("final_response", "")
    except Exception as e:
        final_response_data = f"Error calling final response service: {str(e)}"

    return {
        "messages": [
            AIMessage(content=final_response_data)
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

graph = StateGraph(TravelState)

graph.add_node("flight_agent", flight_agent)
graph.add_node("hotel_agent", hotel_agent)
graph.add_node("itinerary_agent", itinerary_agent)
graph.add_node("final_agent", final_agent)

graph.add_edge(START, "flight_agent")
graph.add_edge("flight_agent", "hotel_agent")
graph.add_edge("hotel_agent", "itinerary_agent")
graph.add_edge("itinerary_agent", "final_agent")
graph.add_edge("final_agent", END)

compiled_graph = graph.compile(checkpointer=checkpointer)

class PlanRequest(BaseModel):
    query: str
    thread_id: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/plan")
def run_plan(request: PlanRequest):
    def event_generator():
        config = {"configurable": {"thread_id": request.thread_id}}
        try:
            for chunk in compiled_graph.stream(
                {
                    "messages": [HumanMessage(content=request.query)],
                    "user_query": request.query,
                    "flight_results": "",
                    "hotel_results": "",
                    "itinerary": "",
                    "llm_calls": 0,
                },
                config=config,
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    serializable_update = {}
                    for key, val in state_update.items():
                        if key == "messages":
                            serializable_update[key] = [
                                {"type": msg.__class__.__name__, "content": msg.content}
                                for msg in val
                            ]
                        else:
                            serializable_update[key] = val
                    
                    yield json.dumps({"node": node_name, "update": serializable_update}) + "\n"
        except Exception as e:
            yield json.dumps({"error": str(e)}) + "\n"

    return StreamingResponse(event_generator(), media_type="application/x-ndjson")
