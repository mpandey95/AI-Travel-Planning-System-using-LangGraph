import os
import requests
from tavily import TavilyClient

def search_flights(query: str) -> str:
    """
    Search for flights using the AviationStack API.
    If the API call fails or returns insufficient results, it falls back to Tavily search for robust flight information.
    """
    aviation_key = os.getenv("AVIATIONSTACK_API_KEY")
    tavily_key = os.getenv("TAVILY_API_KEY")

    # If no AviationStack key is found, fall back directly to Tavily
    if not aviation_key:
        return _fallback_flight_search(query, tavily_key, "AviationStack API key not set in environment.")

    # Try to make a call to AviationStack API (HTTP is required for free tier keys)
    url = "http://api.aviationstack.com/v1/flights"
    params = {
        "access_key": aviation_key,
        "limit": 5
    }

    # Attempt to extract IATA codes or basic parameters from the query to refine the API search
    # e.g., if query contains IATA codes like "DEL", "HND", "NRT"
    words = [w.strip("?,.()[]").upper() for w in query.split()]
    iata_codes = [w for w in words if len(w) == 3 and w.isalpha()]
    
    if len(iata_codes) >= 2:
        params["dep_iata"] = iata_codes[0]
        params["arr_iata"] = iata_codes[1]
    elif len(iata_codes) == 1:
        params["dep_iata"] = iata_codes[0]
    else:
        return _fallback_flight_search(query, tavily_key, "No IATA codes found in the query for AviationStack filtering.")

    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            flights = data.get("data", [])
            if flights:
                flight_details = []
                for flight in flights:
                    flight_num = flight.get("flight", {}).get("number", "N/A")
                    airline = flight.get("airline", {}).get("name", "N/A")
                    dep = flight.get("departure", {}).get("airport", "N/A")
                    arr = flight.get("arrival", {}).get("airport", "N/A")
                    status = flight.get("flight_status", "N/A")
                    dep_time = flight.get("departure", {}).get("estimated", "N/A")
                    flight_details.append(
                        f"Flight: {airline} #{flight_num}\n"
                        f"Departure: {dep} ({dep_time})\n"
                        f"Arrival: {arr}\n"
                        f"Status: {status}\n"
                        f"---"
                    )
                return "\n".join(flight_details)
            else:
                return _fallback_flight_search(query, tavily_key, "AviationStack API returned no flight data for these parameters.")
        else:
            return _fallback_flight_search(query, tavily_key, f"AviationStack API returned status code {response.status_code}.")
    except Exception as e:
        return _fallback_flight_search(query, tavily_key, f"AviationStack lookup error: {str(e)}")


def _fallback_flight_search(query: str, tavily_key: str, reason: str) -> str:
    """
    Fallback method that queries Tavily Search API for flight schedules, rates, and recommendations.
    """
    if not tavily_key:
        return f"Flight Search Failed ({reason}). Fallback Tavily Search failed because TAVILY_API_KEY is not set."

    try:
        tavily = TavilyClient(api_key=tavily_key)
        search_query = f"flights schedule airlines rates for {query}"
        response = tavily.search(query=search_query, max_results=5)
        
        results = response.get("results", [])
        if not results:
            return f"Flight Search Failed ({reason}). Fallback search found no results."

        formatted_results = [f"Note: Flight data compiled via web search fallback (Reason: {reason})\n---"]
        for res in results:
            title = res.get("title", "No Title")
            url = res.get("url", "No URL")
            content = res.get("content", "No Content")
            formatted_results.append(f"Title: {title}\nURL: {url}\nContent: {content}\n---")

        return "\n".join(formatted_results)
    except Exception as e:
        return f"Flight Search Failed ({reason}). Fallback search error: {str(e)}"
