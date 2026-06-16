import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Travel Planner Final Service")

# LLM Selection
has_groq = os.getenv("GROQ_API_KEY") and not os.getenv("GROQ_API_KEY").startswith("gsk_DzfCeV")
has_openai = os.getenv("OPENAI_API_KEY") and not os.getenv("OPENAI_API_KEY").startswith("sk_")

if has_openai:
    llm = ChatOpenAI(model="gpt-4o-mini")
else:
    llm = ChatGroq(model="llama-3.3-70b-versatile")

class FinalRequest(BaseModel):
    flight_results: str
    hotel_results: str
    itinerary: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/final")
def generate_final(request: FinalRequest):
    try:
        final_prompt = f"""
        Generate final travel response.

        Flights:
        {request.flight_results}

        Hotels:
        {request.hotel_results}

        Itinerary:
        {request.itinerary}
        """

        response = llm.invoke([
            HumanMessage(content=final_prompt)
        ])
        return {"final_response": response.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
