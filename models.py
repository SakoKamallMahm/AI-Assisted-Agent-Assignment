from sqlmodel import SQLModel, Field
from typing import Optional
from enum import Enum
from datetime import datetime, timezone

# NOTE: ENUM basically limits the possible values for something like a string that it can accept
#       To set -> role = AgentRole.SALE - To get value -> role.value (returns sales)
#       Why str, Enum and not just Enum as parameter? Because
#       Each enum value is also string-like, that helps FastAPI return JSON like:
#       {"role":"sales"}
#       Enums turn delayed hidden bugs into immediate visible bugs.
#       Instead of finding a bug 3 days later after you added the wrong agent
#       Enum instantly rejects the wrong agent data
#       Enum raises ValueError, if there is a mismatch you can handle it using ValueError

class AgentRole(str, Enum):
    INVENTORY = 'inventory'
    SALES = 'sales'
    SUPPORT = 'support'
    FINANCE = 'finance'
    MARKETING = 'marketing'
    COMMUNICATOR = 'communicator'
    IT = 'it'
    
class AgentStatus(str, Enum):
    AVAILABLE = 'available'
    UNAVAILABLE = 'unavailable'
    BUSY = 'busy'

class TaskStatus(str, Enum):
    COMPLETE = 'complete'
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    FAILED = 'failed'

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str
    is_admin: bool = False

# The actual database table — never exposed directly to the client
class Agent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    role: AgentRole
    status: AgentStatus = AgentStatus.AVAILABLE

# Request DTO — what a client sends to CREATE an agent (no id — not theirs to set)
class AgentCreate(SQLModel):
    name: str
    role: AgentRole

# Response DTO — what the client gets back (safe to expose, can add computed fields)
class AgentRead(SQLModel):
    id: int
    name: str
    role: AgentRole
    status: AgentStatus

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    description: str
    agent_id: Optional[int] = Field(default=None, foreign_key="agent.id")
    status: TaskStatus = TaskStatus.PENDING
    
class TaskCreate(SQLModel):
    description: str
    
class TaskRead(SQLModel):
    id: int
    description: str
    agent_id: Optional[int] = None
    status: TaskStatus
    
# --------- REFRESH TOKENS & REFRESH TOKEN ROTATION ----------------

class RefreshToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    token: str = Field(unique=True, index=True)
    user_id: int = Field(foreign_key="user.id")
    family_id: str  # groups all tokens descended from one login together
    expires_at: datetime
    revoked: bool = False
    user_agent: str = ""
    ip_address: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
# NOTE family_id is what makes theft detection possible: every refresh token issued from the same original login shares one family_id
# If any token in a family is used after already being rotated, you revoke the whole family at once