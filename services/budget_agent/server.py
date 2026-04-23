import uvicorn
from starlette.applications import Starlette
from starlette.routing import Route

from a2a.server.request_handlers.default_request_handler import LegacyRequestHandler
from a2a.server.routes.rest_routes import create_rest_routes
from a2a.server.routes.agent_card_routes import create_agent_card_routes
from a2a.server.events import InMemoryQueueManager
from a2a.server.tasks import InMemoryTaskStore
from a2a.types.a2a_pb2 import AgentCard, AgentCapabilities, AgentSkill

from services.budget_agent.executor import BudgetAgentExecutor


def build_agent_card() -> AgentCard:
    card = AgentCard()
    card.name = "BudgetAgent"
    card.description = (
        "Estime le budget complet d'un voyage : recherche les prix des vols "
        "et des hôtels en temps réel, et calcule le coût de la vie journalier."
    )
    card.version = "1.0.0"
    card.capabilities.CopyFrom(AgentCapabilities())

    skill = card.skills.add()
    skill.id = "estimate_budget"
    skill.name = "Estimer le budget voyage"
    skill.description = (
        "À partir d'une requête en langage naturel, retourne une estimation "
        "budgétaire structurée : vols, hébergement, budget journalier et total."
    )
    skill.input_modes.append("text")
    skill.output_modes.append("text")

    return card


def create_app() -> Starlette:
    agent_card = build_agent_card()
    executor = BudgetAgentExecutor()
    task_store = InMemoryTaskStore()
    queue_manager = InMemoryQueueManager()

    handler = LegacyRequestHandler(
        agent_executor=executor,
        task_store=task_store,
        agent_card=agent_card,
        queue_manager=queue_manager,
    )

    routes: list[Route] = []
    routes += create_agent_card_routes(agent_card)
    routes += create_rest_routes(handler, enable_v0_3_compat=True)

    return Starlette(routes=routes)


app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
