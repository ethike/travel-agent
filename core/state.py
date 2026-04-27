from typing import TypedDict


class TravelState(TypedDict):
    user_query: str
    guardrail_ok: bool
    final_response: str
