from fastapi import APIRouter
from models import Agent
from repositry import agents

router = APIRouter(
    prefix='/agents',
    tags=['Agent']
)

# Manually create agents through docs
@router.post("/", tags=['Agents'])
def create_agent(agent: Agent):
    return agents.create(agent)

# Retrieve all agents
@router.get("/", tags=['Agents'])
def get_all_agents():
    return agents.get_all()
    
# Retrieve agent by ID
@router.get("/", tags=['Agents'])
def get_agent_by_id(id: int):
    return agents.get_by_id(id)