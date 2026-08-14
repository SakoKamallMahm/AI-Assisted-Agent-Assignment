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