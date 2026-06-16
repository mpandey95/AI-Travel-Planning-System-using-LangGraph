import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Travel Planner Itinerary Service")

# LLM Selection
has_groq = os.getenv("GROQ_API_KEY") and not os.getenv("GROQ_API_KEY").startswith("gsk_DzfCeV")
has_openai = os.getenv("OPENAI_API_KEY") and not os.getenv("OPENAI_API_KEY").startswith("sk_")

if has_openai:
    llm = ChatOpenAI(model="gpt-4o-mini")
else:
    llm = ChatGroq(model="llama-3.3-70b-versatile")

class ItineraryRequest(BaseModel):
    user_query: str
    flight_results: str
    hotel_results: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/itinerary")
def generate_itinerary(request: ItineraryRequest):
    try:
        prompt = f"""
        Create a travel itinerary.
        User Query:
        {request.user_query}

        Flight Results:
        {request.flight_results}

        Hotel Results:
        {request.hotel_results}
        """

        response = llm.invoke([
            SystemMessage(content="You are an expert travel planner"),
            HumanMessage(content=prompt)
        ])
        return {"itinerary": response.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
