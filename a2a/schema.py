from typing import List, Literal, Optional
from pydantic import BaseModel


class TextPart(BaseModel):
    type: Literal["text"] = "text"
    text: str


class Message(BaseModel):
    role: Literal["user", "agent"]
    parts: List[TextPart]


class Task(BaseModel):
    id: str
    message: Message


class TaskStatus(BaseModel):
    state: Literal["submitted", "working", "completed", "failed"]


class Artifact(BaseModel):
    parts: List[TextPart]


class TaskResult(BaseModel):
    id: str
    status: TaskStatus
    artifacts: Optional[List[Artifact]] = None
    error: Optional[str] = None
