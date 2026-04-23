import uvicorn
from fastapi import FastAPI
from a2a.schema import Task, TaskResult, TaskStatus, Artifact, TextPart
from a2a.itinerary_agent.agent_card import AGENT_CARD
from a2a.itinerary_agent.agent import run_itinerary_agent

app = FastAPI(title="ItineraryAgent A2A")


@app.get("/.well-known/agent.json")
def agent_card() -> dict:
    return AGENT_CARD


@app.post("/")
def handle_task(task: Task) -> TaskResult:
    try:
        message_text = " ".join(p.text for p in task.message.parts)
        result_text = run_itinerary_agent(message_text)
        return TaskResult(
            id=task.id,
            status=TaskStatus(state="completed"),
            artifacts=[Artifact(parts=[TextPart(text=result_text)])],
        )
    except Exception as e:
        return TaskResult(
            id=task.id,
            status=TaskStatus(state="failed"),
            error=str(e),
        )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
