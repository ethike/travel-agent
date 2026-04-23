from langgraph.graph import StateGraph, END
from core.state import TravelState
from agents.guardrails import guardrails_node
from agents.planner import planner_node, aggregator_node, route_after_planner
from graph.itinerary_subgraph import itinerary_subgraph


def route_after_guardrail(state: TravelState) -> str:
    if state["guardrail_ok"]:
        print("[Graph] Requête validée → Planner")
        return "planner"
    print("[Graph] Requête bloquée par Guardrails")
    return "blocked"


def blocked_node(state: TravelState) -> dict:
    return {"final_response": "Désolé, je suis uniquement conçu pour répondre aux questions de voyage et de tourisme."}


builder = StateGraph(TravelState)

builder.add_node("guardrails",          guardrails_node)
builder.add_node("planner",             planner_node)
builder.add_node("itinerary_subgraph",  itinerary_subgraph)
builder.add_node("aggregator",          aggregator_node)
builder.add_node("blocked",             blocked_node)

builder.set_entry_point("guardrails")

builder.add_conditional_edges("guardrails", route_after_guardrail, {
    "planner":  "planner",
    "blocked":  "blocked",
})

builder.add_conditional_edges("planner", route_after_planner, {
    "itinerary": "itinerary_subgraph",
    "aggregate": "aggregator",
})

# Le subgraph reboucle vers le planner une fois l'itinéraire produit
builder.add_edge("itinerary_subgraph", "planner")

builder.add_edge("aggregator", END)
builder.add_edge("blocked",    END)

graph = builder.compile()
