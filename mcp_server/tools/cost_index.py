from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()
_tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def get_city_cost_index(city: str) -> dict:
    """
    Retourne une estimation du coût de la vie et du budget voyage journalier pour une ville.

    Args:
        city: Nom de la ville (ex: "Prague")
    """
    response = _tavily.search(
        query=f"budget voyage {city} coût par jour repas hébergement transport prix moyen",
        max_results=3,
    )
    return {
        "ville": city,
        "infos_budget": [r["content"] for r in response["results"]],
    }
