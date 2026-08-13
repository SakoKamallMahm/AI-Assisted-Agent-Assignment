from sqlmodel import SQLModel, Field
from typing import Optional

class Agent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    name: str
    role: str
    status: str ="available"

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    description: str
    agent_id: Optional[int] = Field(default=None, foreign_key="agent.id")
    status: str = "pending"