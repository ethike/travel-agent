import os
import requests
from dotenv import load_dotenv

load_dotenv()

DUFFEL_BASE = "https://api.duffel.com"
DUFFEL_VERSION = "v2"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {os.getenv('DUFFEL_ACCESS_TOKEN')}",
        "Duffel-Version": DUFFEL_VERSION,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def get_airport_iata(city: str) -> str:
    """Retourne le code IATA de l'aéroport principal d'une ville via Duffel Places."""
    r = requests.get(
        f"{DUFFEL_BASE}/places/suggestions",
        params={"query": city},
        headers=_headers(),
    )
    r.raise_for_status()
    for place in r.json().get("data", []):
        if place.get("iata_code"):
            return place["iata_code"]
    raise ValueError(f"Code IATA introuvable pour : {city}")


def get_city_coordinates(city: str) -> tuple[float, float]:
    """Retourne les coordonnées GPS d'une ville via Nominatim (OpenStreetMap, sans clé API)."""
    r = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": city, "format": "json", "limit": 1},
        headers={"User-Agent": "travel-agent/1.0"},
    )
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError(f"Coordonnées introuvables pour : {city}")
    return float(data[0]["lat"]), float(data[0]["lon"])
