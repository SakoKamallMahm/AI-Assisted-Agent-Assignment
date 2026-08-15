from fastapi import APIRouter
from models import AgentRead, AgentCreate
from repositry import agents

router = APIRouter(
    prefix='/agents',
    tags=['Agent']
)

# Manually create agents through docs
@router.post("/", tags=['Agents'], response_model=AgentRead)
def create_agent(agent: AgentCreate):
    return agents.create(agent)

# Retrieve all agents
@router.get("/", tags=['Agents'])
def get_all_agents():
    return agents.get_all()
    
# Retrieve agent by ID
@router.get("/{id}", tags=['Agents'])
def get_agent_by_id(id: int):
    return agents.get_by_id(id)