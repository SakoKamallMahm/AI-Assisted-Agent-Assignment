from models import Agent
from sqlmodel import Session, select
from database import engine

def create(agent: Agent):
    with Session(engine) as session:
        session.add(agent)
        session.commit()
        session.refresh(agent)
        return agent

def get_all():
    with Session(engine) as session:
        return session.exec(select(Agent)).all()
    
def get_by_id(id: int):
    with Session(engine) as session:
        return session.exec(select(Agent).where(Agent.id == id)).first()