from fastapi import HTTPException, status
from models import Agent, AgentCreate
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError

def create(agent: AgentCreate, session: Session):
    db_agent = Agent(**agent.model_dump())  # convert DTO → real DB model
    try:
        session.add(db_agent)
        session.commit()
        session.refresh(db_agent)
    except SQLAlchemyError:
        session.rollback()
        raise
    return db_agent

def get_all(session: Session):
    return session.exec(select(Agent)).all()
    
def get_by_id(id: int, session: Session):
    return session.exec(select(Agent).where(Agent.id == id)).first()
    
def delete(id: int, session: Session):
    agent = session.exec(select(Agent).where(Agent.id == id)).first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Agent with id {id} not found!")
    try:
        session.delete(agent)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    return {"detail": f"Agent with id {id} deleted successfully"}