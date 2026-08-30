from fastapi import HTTPException, status
from models import Agent, AgentCreate
from sqlmodel import Session, select
from database import engine

def create(agent: AgentCreate):
    db_agent = Agent(**agent.model_dump())  # convert DTO → real DB model
    with Session(engine) as session:
        session.add(db_agent)
        session.commit()
        session.refresh(db_agent)
        return db_agent

def get_all():
    with Session(engine) as session:
        return session.exec(select(Agent)).all()
    
def get_by_id(id: int):
    with Session(engine) as session:
        return session.exec(select(Agent).where(Agent.id == id)).first()
    
def delete(id: int):
    with Session(engine) as session:
        agent = session.exec(select(Agent).where(Agent.id == id)).first()
        if not agent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Agent with id {id} not found!")
        session.delete(agent)
        session.commit()
        return {"detail": f"Agent with id {id} deleted successfully"}