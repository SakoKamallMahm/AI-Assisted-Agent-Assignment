from sqlmodel import SQLModel, Field
from typing import Optional

# The actual database table — never exposed directly to the client
class Agent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    role: str
    status: str = "available"

# Request DTO — what a client sends to CREATE an agent (no id — not theirs to set)
class AgentCreate(SQLModel):
    name: str
    role: str

# Response DTO — what the client gets back (safe to expose, can add computed fields)
class AgentRead(SQLModel):
    id: int
    name: str
    role: str
    status: str

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    description: str
    agent_id: Optional[int] = Field(default=None, foreign_key="agent.id")
    status: str = "pending"
    
class TaskCreate(SQLModel):
    description: str
    
class TaskRead(SQLModel):
    id: str
    description: str
    agent_id: str
    status: str