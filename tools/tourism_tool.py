from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def tourism_node(state: dict) -> dict:
    results = {}

    for city in state["destinations"]:
        print(f"[Tourisme] Recherche infos pour : {city}")
        response = tavily.search(
            query=f"que visiter {city} top attractions touristiques incontournables",
            max_results=3
        )
        results[city] = [r["content"] for r in response["results"]]

    print(f"[Tourisme] Données récupérées : {list(results.keys())}")
    return {"tourism_data": results}