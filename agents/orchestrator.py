import uuid
import httpx
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from a2a.client import create_client
from a2a.client.client import ClientConfig
from a2a.types.a2a_pb2 import SendMessageRequest, Role

from core.llm_client import llm
from core.state import TravelState


async def _call_a2a_agent(url: str, message: str) -> str:
    try:
        req = SendMessageRequest()
        req.message.message_id = str(uuid.uuid4())
        req.message.role = Role.Value("ROLE_USER")
        part = req.message.parts.add()
        part.text = message

        config = ClientConfig(httpx_client=httpx.AsyncClient(timeout=120.0))
        async with await create_client(url, client_config=config) as client:
            result = ""
            async for response in client.send_message(req):
                if response.HasField("task"):
                    for artifact in response.task.artifacts:
                        for p in artifact.parts:
                            if p.HasField("text"):
                                result += p.text
        return result or "Aucune réponse reçue."
    except Exception as e:
        print(f"[Orchestrateur] ⚠ Erreur agent {url} : {e}")
        return f"Données indisponibles pour cet agent ({str(e)[:120]})"


@tool
async def call_weather_agent(query: str) -> str:
    """Obtient la météo actuelle et les activités saisonnières pour une destination.
    Utilise cet agent pour toute question sur le temps qu'il fait, la météo ou la saison idéale."""
    print(f"[Orchestrateur] → WeatherAgent : {query}")
    return await _call_a2a_agent("http://localhost:8002", query)


@tool
async def call_tourism_agent(query: str) -> str:
    """Obtient les attractions touristiques et les activités à faire dans une destination.
    Utilise cet agent pour toute question sur quoi visiter, que faire, les monuments."""
    print(f"[Orchestrateur] → TourismAgent : {query}")
    return await _call_a2a_agent("http://localhost:8003", query)


@tool
async def call_transport_agent(query: str) -> str:
    """Trouve les options de transport et les vols disponibles entre des villes.
    Utilise cet agent pour toute question sur comment se déplacer, trains, vols, bus."""
    print(f"[Orchestrateur] → TransportAgent : {query}")
    return await _call_a2a_agent("http://localhost:8004", query)


@tool
async def call_budget_agent(query: str) -> str:
    """Estime le budget complet d'un voyage : vols, hôtels et coût de la vie.
    Utilise cet agent pour toute question sur les prix, le budget ou les coûts."""
    print(f"[Orchestrateur] → BudgetAgent : {query}")
    return await _call_a2a_agent("http://localhost:8001", query)


TOOLS = [call_weather_agent, call_tourism_agent, call_transport_agent, call_budget_agent]

SYSTEM_PROMPT = """Tu es un agent orchestrateur spécialisé en conseil voyage.
Tu as accès à quatre agents spécialisés :
- call_weather_agent : météo et activités saisonnières
- call_tourism_agent : attractions touristiques et activités
- call_transport_agent : options de transport et vols
- call_budget_agent : estimation du budget (vols, hôtels, coût de la vie)

Utilise uniquement les agents nécessaires selon la question posée.
Synthétise leurs réponses en une réponse claire, structurée et agréable en français."""


async def orchestrator_node(state: TravelState) -> dict:
    print(f"[Orchestrateur] Requête reçue : {state['user_query']}")
    agent = create_react_agent(llm, TOOLS, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({
        "messages": [HumanMessage(content=state["user_query"])]
    })
    return {"final_response": result["messages"][-1].content}
