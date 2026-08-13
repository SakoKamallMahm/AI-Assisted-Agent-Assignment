from models import Task
from sqlmodel import Session, select
from database import engine

def create(task: Task):
    with Session(engine) as session:
        session.add(task)
        session.commit()
        session.refresh(task)
        return task
    
def get_all():
    with Session(engine) as session:
        return session.exec(select(Task)).all()
    
def get_by_id(id:int):
    with Session(engine) as session:
        return session.exec(select(Task).where(Task.id == id))