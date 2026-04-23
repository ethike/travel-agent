from uuid import uuid4
import httpx
from a2a.schema import Task, TaskResult, Message, TextPart


class A2AClient:
    def __init__(self, agent_url: str, timeout: float = 120.0):
        self.agent_url = agent_url.rstrip("/")
        self.timeout = timeout

    def get_agent_card(self) -> dict:
        r = httpx.get(f"{self.agent_url}/.well-known/agent.json")
        r.raise_for_status()
        return r.json()

    def send_task(self, message: str) -> str:
        """Envoie une tâche à l'agent et retourne le texte de la réponse."""
        task = Task(
            id=str(uuid4()),
            message=Message(role="user", parts=[TextPart(text=message)]),
        )
        r = httpx.post(
            self.agent_url,
            json=task.model_dump(),
            timeout=self.timeout,
        )
        r.raise_for_status()
        result = TaskResult(**r.json())

        if result.status.state == "failed":
            raise RuntimeError(f"Erreur agent A2A : {result.error}")

        if result.artifacts:
            return " ".join(
                part.text
                for artifact in result.artifacts
                for part in artifact.parts
                if hasattr(part, "text")
            )
        return ""
