from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from core.llm_client import llm

MCP_URL = "http://localhost:8006/mcp"

SYSTEM_PROMPT = """Tu es un agent spécialisé en transport et déplacements.
Pour chaque demande, utilise les outils disponibles pour trouver les options
de transport entre les villes (train, bus, avion, ferry) et les vols disponibles.
Réponds en français avec des informations pratiques sur les durées et les prix."""

TRANSPORT_TOOLS = ("get_transport_options", "search_flights")


async def run_transport_agent(user_message: str) -> str:
    print(f"[TransportAgent] Message reçu : {user_message}")

    client = MultiServerMCPClient({
        "travel-tools": {
            "url": MCP_URL,
            "transport": "streamable_http",
        }
    })
    all_tools = await client.get_tools()
    tools = [t for t in all_tools if t.name in TRANSPORT_TOOLS]

    agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({
        "messages": [HumanMessage(content=user_message)]
    })

    final = result["messages"][-1].content
    print("[TransportAgent] Réponse générée ✓")
    return final
