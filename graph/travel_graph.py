from langgraph.graph import StateGraph, END

from core.state import TravelState
from agents.guardrails import guardrails_node
from agents.orchestrator import orchestrator_node


def route_after_guardrail(state: TravelState) -> str:
    if state["guardrail_ok"]:
        print("[Graph] Requête validée → Orchestrateur")
        return "orchestrator"
    print("[Graph] Requête bloquée par Guardrails")
    return "blocked"


def blocked_node(state: TravelState) -> dict:
    return {"final_response": "Désolé, je suis uniquement conçu pour répondre aux questions de voyage et de tourisme."}


builder = StateGraph(TravelState)

builder.add_node("guardrails",    guardrails_node)
builder.add_node("orchestrator",  orchestrator_node)
builder.add_node("blocked",       blocked_node)

builder.set_entry_point("guardrails")

builder.add_conditional_edges("guardrails", route_after_guardrail, {
    "orchestrator": "orchestrator",
    "blocked":      "blocked",
})

builder.add_edge("orchestrator", END)
builder.add_edge("blocked",      END)

graph = builder.compile()
