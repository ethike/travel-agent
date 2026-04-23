from typing import Optional
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()
_tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def search_activities(city: str, month: Optional[str] = None) -> dict:
    """
    Recherche des activités et expériences à faire dans une ville.

    Args:
        city: Nom de la ville (ex: "Amsterdam")
        month: Mois du voyage (ex: "juillet") pour adapter les suggestions
    """
    query = f"meilleures activités expériences à faire {city}"
    if month:
        query += f" en {month}"

    response = _tavily.search(query=query, max_results=4)
    return {
        "ville": city,
        "mois": month,
        "activites": [r["content"] for r in response["results"]],
    }
