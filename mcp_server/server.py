from typing import Optional
from mcp.server.fastmcp import FastMCP

from mcp_server.tools.flights import search_flights as _search_flights
from mcp_server.tools.hotels import search_hotels as _search_hotels
from mcp_server.tools.weather import get_weather as _get_weather
from mcp_server.tools.tourism import get_tourism_info as _get_tourism_info
from mcp_server.tools.activities import search_activities as _search_activities
from mcp_server.tools.transport import get_transport_options as _get_transport_options
from mcp_server.tools.cost_index import get_city_cost_index as _get_city_cost_index

mcp = FastMCP("travel-tools", host="0.0.0.0", port=8006)


@mcp.tool()
def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    adults: int = 1,
    return_date: Optional[str] = None,
) -> dict:
    """Recherche des offres de vols entre deux villes via Amadeus.
    departure_date et return_date au format YYYY-MM-DD."""
    return _search_flights(origin, destination, departure_date, adults, return_date)


@mcp.tool()
def search_hotels(
    city: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
) -> dict:
    """Recherche des hôtels disponibles dans une ville via Amadeus.
    check_in et check_out au format YYYY-MM-DD."""
    return _search_hotels(city, check_in, check_out, adults)


@mcp.tool()
def get_weather(city: str) -> dict:
    """Retourne les conditions météo actuelles d'une ville."""
    return _get_weather(city)


@mcp.tool()
def get_tourism_info(city: str) -> dict:
    """Retourne les principales attractions touristiques d'une ville."""
    return _get_tourism_info(city)


@mcp.tool()
def search_activities(city: str, month: Optional[str] = None) -> dict:
    """Recherche des activités et expériences à faire dans une ville.
    month est optionnel (ex: 'juillet') pour adapter les suggestions à la saison."""
    return _search_activities(city, month)


@mcp.tool()
def get_transport_options(origin: str, destination: str) -> dict:
    """Retourne les options de transport entre deux villes (train, bus, avion, ferry...)."""
    return _get_transport_options(origin, destination)


@mcp.tool()
def get_city_cost_index(city: str) -> dict:
    """Retourne une estimation du budget voyage journalier pour une ville."""
    return _get_city_cost_index(city)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
