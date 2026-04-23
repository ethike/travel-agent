import requests
from .duffel_client import DUFFEL_BASE, _headers, get_city_coordinates


def search_hotels(
    city: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
) -> dict:
    """
    Recherche des hébergements disponibles dans une ville via Duffel Stays.
    Les coordonnées GPS sont obtenues automatiquement via Nominatim (OpenStreetMap).

    Args:
        city: Nom de la ville (ex: "Barcelone")
        check_in: Date d'arrivée au format YYYY-MM-DD
        check_out: Date de départ au format YYYY-MM-DD
        adults: Nombre d'adultes
    """
    lat, lon = get_city_coordinates(city)

    payload = {
        "data": {
            "check_in_date": check_in,
            "check_out_date": check_out,
            "rooms": 1,
            "guests": [{"type": "adult"} for _ in range(adults)],
            "location": {
                "radius": {
                    "distance": 5,
                    "distance_unit": "km",
                    "geographic_coordinates": {
                        "latitude": lat,
                        "longitude": lon,
                    },
                }
            },
        }
    }

    r = requests.post(f"{DUFFEL_BASE}/stays/search", json=payload, headers=_headers())
    r.raise_for_status()

    results = r.json().get("data", {}).get("results", [])[:5]
    hotels = []
    for item in results:
        accommodation = item.get("accommodation", {})
        cheapest_rate = min(item.get("rates", [{}]), key=lambda x: float(x.get("total_amount", 0) or 0), default={})
        hotels.append({
            "nom": accommodation.get("name", "N/A"),
            "etoiles": accommodation.get("rating", "N/A"),
            "adresse": accommodation.get("location", {}).get("address", {}).get("line_one", "N/A"),
            "prix_total": f"{cheapest_rate.get('total_amount', 'N/A')} {cheapest_rate.get('total_currency', '')}",
            "type_chambre": cheapest_rate.get("room_type", {}).get("name", "Standard"),
        })

    return {
        "ville": city,
        "check_in": check_in,
        "check_out": check_out,
        "adultes": adults,
        "hotels": hotels,
    }
