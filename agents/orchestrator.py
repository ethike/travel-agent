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

AGENT_PORTS = [8001, 8002, 8003, 8004]


async def _fetch_agent_card(port: int) -> dict | None:
    url = f"http://localhost:{port}/.well-known/agent-card.json"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        print(f"[Orchestrateur] ⚠ Impossible de joindre l'agent sur le port {port} : {e}")
        return None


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


def _make_tool(agent_name: str, description: str, base_url: str):
    async def agent_tool(query: str) -> str:
        print(f"[Orchestrateur] → {agent_name} : {query}")
        return await _call_a2a_agent(base_url, query)

    agent_tool.__name__ = agent_name
    agent_tool.__doc__ = description
    return tool(agent_tool)


async def build_tools() -> list:
    tools = []
    for port in AGENT_PORTS:
        card = await _fetch_agent_card(port)
        if card is None:
            continue

        name = card.get("name", f"agent_{port}")
        description = card.get("description", "")
        base_url = f"http://localhost:{port}"

        tools.append(_make_tool(name, description, base_url))
        print(f"[Orchestrateur] ✓ Agent découvert : {name} ({base_url})")

    return tools


def _build_system_prompt(tools: list) -> str:
    tool_lines = "\n".join(f"- {t.name} : {t.description}" for t in tools)
    return f"""Tu es un agent orchestrateur spécialisé en conseil voyage.
Tu as accès aux agents spécialisés suivants :
{tool_lines}

Utilise uniquement les agents nécessaires selon la question posée.
Synthétise leurs réponses en une réponse claire, structurée et agréable en français."""


async def orchestrator_node(state: TravelState) -> dict:
    print(f"[Orchestrateur] Requête reçue : {state['user_query']}")
    tools = await build_tools()
    system_prompt = _build_system_prompt(tools)
    agent = create_react_agent(llm, tools, prompt=system_prompt)
    result = await agent.ainvoke({
        "messages": [HumanMessage(content=state["user_query"])]
    })
    return {"final_response": result["messages"][-1].content}
