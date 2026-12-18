import httpx
from typing import List, Dict, Any
from config import settings

async def search_tavily(query: str, max_results: int = 3) -> List[Dict[str, str]]:
    """Performs a search using the Tavily API, returning structured results."""
    if not settings.TAVILY_API_KEY:
        return [{"source": "Tavily (Fallback)", "content": f"Missing TAVILY_API_KEY. Simulated result for: {query}"}]
        
    url = "https://api.tavily.com/search"
    headers = {"Content-Type": "application/json"}
    payload = {
        "api_key": settings.TAVILY_API_KEY,
        "query": query,
        "search_depth": "basic",
        "include_answer": False,
        "max_results": max_results
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            return [{"source": r.get("url", "Tavily"), "content": r.get("content", "")} for r in data.get("results", [])]
    except Exception as e:
        return [{"source": "Tavily API Error", "content": str(e)}]

async def search_brave(query: str, count: int = 3) -> List[Dict[str, str]]:
    """Performs a search using the Brave Search API."""
    if not settings.BRAVE_API_KEY:
        return [{"source": "Brave (Fallback)", "content": f"Missing BRAVE_API_KEY. Simulated result for: {query}"}]
        
    url = "https://api.search.brave.com/res/v1/web/search"
    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": settings.BRAVE_API_KEY
    }
    params = {"q": query, "count": count}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            results = data.get("web", {}).get("results", [])
            return [{"source": r.get("url", "Brave"), "content": r.get("description", "")} for r in results]
    except Exception as e:
        return [{"source": "Brave API Error", "content": str(e)}]

async def search_google(query: str, count: int = 3) -> List[Dict[str, str]]:
    """Performs a search using the Google Custom Search API."""
    if not settings.GOOGLE_API_KEY or not settings.GOOGLE_CX:
        return [{"source": "Google (Fallback)", "content": f"Missing GOOGLE_API_KEY or GOOGLE_CX. Simulated result for: {query}"}]
        
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": settings.GOOGLE_API_KEY,
        "cx": settings.GOOGLE_CX,
        "q": query,
        "num": count
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            results = data.get("items", [])
            return [{"source": r.get("link", "Google"), "content": r.get("snippet", "")} for r in results]
    except Exception as e:
        return [{"source": "Google API Error", "content": str(e)}]

