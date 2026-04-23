from a2a.client import A2AClient

BUDGET_AGENT_URL = "http://localhost:8001"
ITINERARY_AGENT_URL = "http://localhost:8002"


def budget_node(state: dict) -> dict:
    print("[Graph] Appel BudgetAgent via A2A...")
    client = A2AClient(BUDGET_AGENT_URL)
    result = client.send_task(
        f"Estime le budget pour ce voyage : {state['user_query']}. "
        f"Destinations : {', '.join(state['destinations'])}."
    )
    print("[Graph] BudgetAgent ✓")
    return {"budget_result": result}


def itinerary_node(state: dict) -> dict:
    print("[Graph] Appel ItineraryAgent via A2A...")
    client = A2AClient(ITINERARY_AGENT_URL)

    message = (
        f"Crée un itinéraire pour ce voyage : {state['user_query']}. "
        f"Destinations : {', '.join(state['destinations'])}. "
        f"Budget estimé : {state.get('budget_result', 'non précisé')}."
    )
    result = client.send_task(message)
    print("[Graph] ItineraryAgent ✓")
    return {"itinerary": result}
