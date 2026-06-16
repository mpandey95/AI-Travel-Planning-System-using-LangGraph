import os
from tavily import TavilyClient

def tavily_search(query: str) -> str:
    """
    Search the web using Tavily Search API and return formatted results.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Error: TAVILY_API_KEY is not set in environment variables."

    try:
        tavily = TavilyClient(api_key=api_key)
        # Perform search
        response = tavily.search(query=query, max_results=5)
        
        results = response.get("results", [])
        if not results:
            return f"No search results found for query: '{query}'"

        formatted_results = []
        for res in results:
            title = res.get("title", "No Title")
            url = res.get("url", "No URL")
            content = res.get("content", "No Content")
            formatted_results.append(f"Title: {title}\nURL: {url}\nContent: {content}\n---")

        return "\n".join(formatted_results)
    except Exception as e:
        return f"Error executing Tavily search: {str(e)}"
