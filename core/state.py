from typing import TypedDict, List, Annotated

def merge_dicts(a: dict, b: dict) -> dict:
    return {**a, **b}

class TravelState(TypedDict):
    user_query: str
    destinations: List[str]
    weather_data:   Annotated[dict, merge_dicts]
    tourism_data:   Annotated[dict, merge_dicts]
    budget_result:  str   # sortie du BudgetAgent A2A
    itinerary:      str   # sortie de l'ItineraryAgent A2A
    guardrail_ok:   bool
    final_response: str