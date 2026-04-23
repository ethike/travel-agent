from typing import TypedDict, List


class TravelState(TypedDict):
    user_query: str
    guardrail_ok: bool
    destinations: List[str]
    itinerary: str
    final_response: str


class ItineraryState(TypedDict):
    user_query: str
    destinations: List[str]
    params: dict
    weather_data: dict
    tourism_data: dict
    activities_data: dict
    transport_data: dict
    budget_data: str
    itinerary: str
