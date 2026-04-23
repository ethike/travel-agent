import uuid
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events.event_queue_v2 import EventQueue
from a2a.types.a2a_pb2 import Task, TaskStatus, TaskState, Artifact, Part
from services.budget_agent.agent import run_budget_agent


class BudgetAgentExecutor(AgentExecutor):

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        user_text = context.get_user_input()
        print(f"[BudgetAgentExecutor] Message reçu : {user_text}")

        result_text = run_budget_agent(user_text)

        task = Task()
        task.id = context.task_id or str(uuid.uuid4())
        task.status.state = TaskState.Value("TASK_STATE_COMPLETED")

        artifact = task.artifacts.add()
        artifact.artifact_id = str(uuid.uuid4())
        part = artifact.parts.add()
        part.text = result_text

        await event_queue.enqueue_event(task)

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = Task()
        task.id = context.task_id or str(uuid.uuid4())
        task.status.state = TaskState.Value("TASK_STATE_CANCELED")
        await event_queue.enqueue_event(task)
