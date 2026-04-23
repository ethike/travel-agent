from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def weather_node(state: dict) -> dict:
    results = {}

    for city in state["destinations"]:
        print(f"[Météo] Recherche météo pour : {city}")
        response = tavily.search(
            query=f"météo maintenant {city} température actuelle",
            max_results=2
        )
        results[city] = response["results"][0]["content"]

    print(f"[Météo] Données récupérées : {list(results.keys())}")
    return {"weather_data": results}