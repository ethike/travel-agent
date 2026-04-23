from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()
_tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def get_weather(city: str) -> dict:
    """
    Retourne les conditions météo actuelles d'une ville.

    Args:
        city: Nom de la ville (ex: "Lisbonne")
    """
    response = _tavily.search(
        query=f"météo maintenant {city} température actuelle",
        max_results=2,
    )
    content = response["results"][0]["content"] if response["results"] else "Données indisponibles"
    return {"ville": city, "meteo": content}
