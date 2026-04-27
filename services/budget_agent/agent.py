from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent

from core.llm_client import llm

MCP_URL = "http://localhost:8006/mcp"

SYSTEM_PROMPT = """Tu es un agent spécialisé en budget voyage.
Pour chaque demande, utilise les outils disponibles pour :
1. Rechercher les vols disponibles et leurs prix
2. Rechercher les hôtels disponibles et leurs tarifs
3. Obtenir le coût de la vie journalier de la destination
Synthétise ces données en une estimation budgétaire claire en français :
vols, hébergement, budget journalier et budget total."""

BUDGET_TOOLS = ("search_flights", "search_hotels", "get_city_cost_index")


async def run_budget_agent(user_message: str) -> str:
    print(f"[BudgetAgent] Message reçu : {user_message}")

    client = MultiServerMCPClient({
        "travel-tools": {
            "url": MCP_URL,
            "transport": "streamable_http",
        }
    })
    all_tools = await client.get_tools()
    tools = [t for t in all_tools if t.name in BUDGET_TOOLS]

    agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({
        "messages": [HumanMessage(content=user_message)]
    })

    final = result["messages"][-1].content
    print("[BudgetAgent] Estimation générée ✓")
    return final
