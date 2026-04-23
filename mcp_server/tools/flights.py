from typing import Optional
import requests
from .duffel_client import DUFFEL_BASE, _headers, get_airport_iata


def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: Optional[str] = None,
) -> dict:
    """
    Recherche des offres de vols entre deux villes via Duffel.

    Args:
        origin: Ville de départ (ex: "Paris")
        destination: Ville d'arrivée (ex: "Rome")
        departure_date: Date de départ au format YYYY-MM-DD
        adults: Nombre de passagers adultes
        return_date: Date de retour au format YYYY-MM-DD (optionnel, aller-retour)
    """
    origin_code = get_airport_iata(origin)
    dest_code = get_airport_iata(destination)

    slices = [{"origin": origin_code, "destination": dest_code, "departure_date": departure_date}]
    if return_date:
        slices.append({"origin": dest_code, "destination": origin_code, "departure_date": return_date})

    payload = {
        "data": {
            "slices": slices,
            "passengers": [{"type": "adult"} for _ in range(adults)],
            "cabin_class": "economy",
        }
    }

    r = requests.post(f"{DUFFEL_BASE}/air/offer_requests", json=payload, headers=_headers())
    r.raise_for_status()
    offer_request_id = r.json()["data"]["id"]

    r2 = requests.get(
        f"{DUFFEL_BASE}/air/offers",
        params={"offer_request_id": offer_request_id, "sort": "total_amount", "limit": 5},
        headers=_headers(),
    )
    r2.raise_for_status()

    offers = []
    for offer in r2.json().get("data", [])[:5]:
        outbound = offer["slices"][0]
        segment = outbound["segments"][0]
        offers.append({
            "compagnie": segment["marketing_carrier"]["name"],
            "numero_vol": segment["marketing_carrier_flight_number"],
            "depart": segment["departing_at"],
            "arrivee": segment["arriving_at"],
            "duree": outbound["duration"],
            "escales": len(outbound["segments"]) - 1,
            "prix": f"{offer['total_amount']} {offer['total_currency']}",
        })

    return {
        "origine": origin,
        "destination": destination,
        "date_depart": departure_date,
        "date_retour": return_date,
        "passagers": adults,
        "offres": offers,
    }
