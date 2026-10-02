from fastapi import APIRouter, Depends
from sqlmodel import Session
from models import AgentRead, AgentCreate
from repositry import agents
from database import get_session
from authentication.dependencies import get_current_user, verify_csrf
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix='/agents',
    tags=['Agent']
)

# Manually create agents through docs
@router.post("/", tags=['Agents'], response_model=AgentRead)
def create_agent(agent: AgentCreate, current_user: dict = Depends(get_current_user), _: None = Depends(verify_csrf),
                 session: Session = Depends(get_session)):
    logger.info(f"Agent manually created by user: {current_user['username']}")
    return agents.create(agent, session)

# Retrieve all agents
@router.get("/", tags=['Agents'])
def get_all_agents(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    logger.info(f"All agents retrieved by user: {current_user['username']}")
    return agents.get_all(session)
    
# Retrieve agent by ID
@router.get("/{id}", tags=['Agents'])
def get_agent_by_id(id: int, current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    logger.info(f"Agent with id {id} retrieved by user: {current_user['username']}")
    return agents.get_by_id(id, session)

# Delete an agent by ID
@router.delete("/{id}")
def delete_agent(id: int, current_user: dict = Depends(get_current_user), _: None = Depends(verify_csrf),
                 session: Session = Depends(get_session)):
    logger.info(
        f"Agent with id {id} deleted by user: {current_user['username']}"
    )
    return agents.delete(id, session)