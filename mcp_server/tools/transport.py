from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()
_tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def get_transport_options(origin: str, destination: str) -> dict:
    """
    Retourne les options de transport entre deux villes (train, bus, avion, ferry...).

    Args:
        origin: Ville de départ (ex: "Paris")
        destination: Ville d'arrivée (ex: "Barcelone")
    """
    response = _tavily.search(
        query=f"comment aller de {origin} à {destination} train bus avion durée prix",
        max_results=3,
    )
    return {
        "origine": origin,
        "destination": destination,
        "options": [r["content"] for r in response["results"]],
    }
