from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()
_tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def get_tourism_info(city: str) -> dict:
    """
    Retourne les principales attractions touristiques d'une ville.

    Args:
        city: Nom de la ville (ex: "Séville")
    """
    response = _tavily.search(
        query=f"que visiter {city} top attractions touristiques incontournables",
        max_results=3,
    )
    return {
        "ville": city,
        "attractions": [r["content"] for r in response["results"]],
    }
