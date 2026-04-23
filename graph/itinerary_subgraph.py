import json
import uuid
import asyncio
from langgraph.graph import StateGraph, END

from core.state import ItineraryState
from core.llm_client import llm
from mcp_server.tools.weather import get_weather
from mcp_server.tools.tourism import get_tourism_info
from mcp_server.tools.activities import search_activities
from mcp_server.tools.transport import get_transport_options

import httpx
from a2a.client import create_client
from a2a.client.client import ClientConfig
from a2a.types.a2a_pb2 import SendMessageRequest, Role


# ── Nœud 1 : extraction des paramètres ──────────────────────────────────────

def extract_params_node(state: ItineraryState) -> dict:
    print("[Itinerary] Extraction des paramètres...")
    prompt = f"""
    Extrais les informations de voyage depuis ce message.
    Réponds UNIQUEMENT avec un objet JSON valide contenant ces champs :
    - "destinations": liste ordonnée de villes à visiter (list of strings)
    - "origin": ville de départ (string)
    - "duration_days": durée totale du voyage en jours (integer, estime si non précisé)
    - "month": mois du voyage en français (string, ex: "juillet"), ou null si non précisé

    Message : {state['user_query']}
    """
    response = llm.invoke(prompt)
    content = response.content.strip()
    if content.startswith("```"):
        content = content.split("```")[1].lstrip("json").strip()
    params = json.loads(content)
    print(f"[Itinerary] Paramètres extraits : {params}")
    return {"params": params}


# ── Nœud 2 : collecte des données via MCP ───────────────────────────────────

def collect_data_node(state: ItineraryState) -> dict:
    print("[Itinerary] Collecte des données (météo, tourisme, activités, transport)...")
    params = state["params"]
    destinations = params.get("destinations", state["destinations"])
    origin = params.get("origin", "")

    weather_data, tourism_data, activities_data, transport_data = {}, {}, {}, {}

    for dest in destinations:
        try:
            weather_data[dest] = get_weather(dest)
        except Exception as e:
            weather_data[dest] = {"erreur": str(e)}
        try:
            tourism_data[dest] = get_tourism_info(dest)
        except Exception as e:
            tourism_data[dest] = {"erreur": str(e)}
        try:
            activities_data[dest] = search_activities(dest, month=params.get("month"))
        except Exception as e:
            activities_data[dest] = {"erreur": str(e)}

    all_cities = [origin] + destinations
    for i in range(len(all_cities) - 1):
        key = f"{all_cities[i]}_vers_{all_cities[i+1]}"
        try:
            transport_data[key] = get_transport_options(all_cities[i], all_cities[i+1])
        except Exception as e:
            transport_data[key] = {"erreur": str(e)}

    print("[Itinerary] Données collectées ✓")
    return {
        "weather_data": weather_data,
        "tourism_data": tourism_data,
        "activities_data": activities_data,
        "transport_data": transport_data,
    }


# ── Nœud 3 : appel A2A vers budget_agent (async) ────────────────────────────

async def budget_node(state: ItineraryState) -> dict:
    print("[Itinerary] Appel A2A vers BudgetAgent...")

    req = SendMessageRequest()
    req.message.message_id = str(uuid.uuid4())
    req.message.role = Role.Value("ROLE_USER")
    part = req.message.parts.add()
    part.text = (
        f"Estime le budget pour ce voyage : {state['user_query']}. "
        f"Destinations : {', '.join(state['destinations'])}."
    )

    config = ClientConfig(httpx_client=httpx.AsyncClient(timeout=120.0))
    async with await create_client("http://localhost:8001", client_config=config) as client:
        budget_text = ""
        async for response in client.send_message(req):
            if response.HasField("task"):
                for artifact in response.task.artifacts:
                    for p in artifact.parts:
                        if p.HasField("text"):
                            budget_text += p.text

    print("[Itinerary] Budget reçu ✓")
    return {"budget_data": budget_text}


# ── Nœud 4 : synthèse de l'itinéraire ───────────────────────────────────────

def synthesize_node(state: ItineraryState) -> dict:
    print("[Itinerary] Génération de l'itinéraire...")
    params = state["params"]

    prompt = f"""
    L'utilisateur demande : {state['user_query']}

    Budget estimé (fourni par BudgetAgent) :
    {state.get('budget_data', 'Non disponible')}

    Données collectées :
    - Météo : {json.dumps(state['weather_data'], ensure_ascii=False)}
    - Tourisme : {json.dumps(state['tourism_data'], ensure_ascii=False)}
    - Activités : {json.dumps(state['activities_data'], ensure_ascii=False)}
    - Transport : {json.dumps(state['transport_data'], ensure_ascii=False)}

    Génère un itinéraire voyage complet en français, organisé jour par jour.
    Pour chaque journée : matin / après-midi / soirée avec des activités concrètes.
    Intègre la météo, les transports, le budget et des conseils pratiques.
    Durée totale : {params.get('duration_days', 'à déterminer')} jours.
    """
    response = llm.invoke(prompt)
    print("[Itinerary] Itinéraire généré ✓")
    return {"itinerary": response.content}


# ── Construction du subgraph ─────────────────────────────────────────────────

builder = StateGraph(ItineraryState)

builder.add_node("extract_params", extract_params_node)
builder.add_node("collect_data",   collect_data_node)
builder.add_node("budget",         budget_node)
builder.add_node("synthesize",     synthesize_node)

builder.set_entry_point("extract_params")
builder.add_edge("extract_params", "collect_data")
builder.add_edge("collect_data",   "budget")
builder.add_edge("budget",         "synthesize")
builder.add_edge("synthesize",     END)

itinerary_subgraph = builder.compile()
