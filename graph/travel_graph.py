from langgraph.graph import StateGraph, END
from core.state import TravelState
from agents.guardrails import guardrails_node
from agents.planner import planner_node, aggregator_node
from agents.a2a_nodes import budget_node, itinerary_node
from tools.weather_tool import weather_node
from tools.tourism_tool import tourism_node


def route_after_guardrail(state: TravelState):
    if state["guardrail_ok"]:
        print("[Graph] Requête validée → Planner")
        return "planner"
    print("[Graph] Requête bloquée par Guardrails")
    return "blocked"


builder = StateGraph(TravelState)

builder.add_node("guardrails",       guardrails_node)
builder.add_node("planner",          planner_node)
builder.add_node("weather_agent",    weather_node)
builder.add_node("tourism_agent",    tourism_node)
builder.add_node("budget_agent",     budget_node)      # A2A
builder.add_node("itinerary_agent",  itinerary_node)   # A2A
builder.add_node("aggregator",       aggregator_node)


def blocked_node(state: dict) -> dict:
    return {"final_response": "Désolé, je suis uniquement conçu pour répondre aux questions de voyage et de tourisme."}


builder.add_node("blocked", blocked_node)

# Flux principal
builder.set_entry_point("guardrails")
builder.add_conditional_edges("guardrails", route_after_guardrail)

# Après le planner : weather, tourism et budget en parallèle
builder.add_edge("planner", "weather_agent")
builder.add_edge("planner", "tourism_agent")
builder.add_edge("planner", "budget_agent")

# L'itinéraire attend que tout soit prêt
builder.add_edge("weather_agent", "itinerary_agent")
builder.add_edge("tourism_agent", "itinerary_agent")
builder.add_edge("budget_agent",  "itinerary_agent")

# L'agrégateur consolide itinéraire + budget en réponse finale
builder.add_edge("itinerary_agent", "aggregator")
builder.add_edge("aggregator", END)
builder.add_edge("blocked", END)

graph = builder.compile()
