from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from core.llm_client import llm

MCP_URL = "http://localhost:8006/mcp"

SYSTEM_PROMPT = """Tu es un agent spécialisé en tourisme et attractions.
Pour chaque demande, utilise les outils disponibles pour obtenir les informations
touristiques d'une ville et des activités à faire sur place.
Réponds en français avec des recommandations concrètes et pratiques."""

TOURISM_TOOLS = ("get_tourism_info", "search_activities")


async def run_tourism_agent(user_message: str) -> str:
    print(f"[TourismAgent] Message reçu : {user_message}")

    client = MultiServerMCPClient({
        "travel-tools": {
            "url": MCP_URL,
            "transport": "streamable_http",
        }
    })
    all_tools = await client.get_tools()
    tools = [t for t in all_tools if t.name in TOURISM_TOOLS]

    agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({
        "messages": [HumanMessage(content=user_message)]
    })

    final = result["messages"][-1].content
    print("[TourismAgent] Réponse générée ✓")
    return final
