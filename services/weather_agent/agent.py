from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from core.llm_client import llm

MCP_URL = "http://localhost:8006/mcp"

SYSTEM_PROMPT = """Tu es un agent spécialisé en météo et activités saisonnières.
Pour chaque demande, utilise les outils disponibles pour obtenir la météo actuelle
de la ville et, si pertinent, suggérer des activités adaptées à la saison.
Réponds en français de façon concise et pratique."""

WEATHER_TOOLS = ("get_weather", "search_activities")


async def run_weather_agent(user_message: str) -> str:
    print(f"[WeatherAgent] Message reçu : {user_message}")

    client = MultiServerMCPClient({
        "travel-tools": {
            "url": MCP_URL,
            "transport": "streamable_http",
        }
    })
    all_tools = await client.get_tools()
    tools = [t for t in all_tools if t.name in WEATHER_TOOLS]

    agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({
        "messages": [HumanMessage(content=user_message)]
    })

    final = result["messages"][-1].content
    print("[WeatherAgent] Réponse générée ✓")
    return final
