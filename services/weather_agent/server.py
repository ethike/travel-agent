import uvicorn
from starlette.applications import Starlette
from starlette.routing import Route

from a2a.server.request_handlers.default_request_handler import LegacyRequestHandler
from a2a.server.routes.jsonrpc_routes import create_jsonrpc_routes
from a2a.server.routes.agent_card_routes import create_agent_card_routes
from a2a.server.events import InMemoryQueueManager
from a2a.server.tasks import InMemoryTaskStore
from a2a.types.a2a_pb2 import AgentCard, AgentCapabilities
from a2a.utils.constants import PROTOCOL_VERSION_1_0
from a2a.client.client_factory import TransportProtocol

from services.weather_agent.executor import WeatherAgentExecutor

RPC_URL = "/rpc"
BASE_URL = "http://localhost:8002"


def build_agent_card() -> AgentCard:
    card = AgentCard()
    card.name = "WeatherAgent"
    card.description = "Fournit les conditions météo actuelles et des activités adaptées à la saison pour une destination."
    card.version = "1.0.0"
    card.capabilities.CopyFrom(AgentCapabilities())

    interface = card.supported_interfaces.add()
    interface.url = f"{BASE_URL}{RPC_URL}"
    interface.protocol_binding = TransportProtocol.JSONRPC
    interface.protocol_version = PROTOCOL_VERSION_1_0

    skill = card.skills.add()
    skill.id = "get_weather_and_activities"
    skill.name = "Météo et activités saisonnières"
    skill.description = "Retourne la météo actuelle et des suggestions d'activités pour une ville et une période donnée."
    skill.input_modes.append("text")
    skill.output_modes.append("text")

    return card


def create_app() -> Starlette:
    agent_card = build_agent_card()
    executor = WeatherAgentExecutor()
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
    routes += create_jsonrpc_routes(handler, rpc_url=RPC_URL)

    return Starlette(routes=routes)


app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
