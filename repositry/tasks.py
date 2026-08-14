from models import Task, TaskCreate
from sqlmodel import Session, select
from database import engine

def create(task: TaskCreate):
    db_task = Task(**task.model_dump())
    with Session(engine) as session:
        session.add(db_task)
        session.commit()
        session.refresh(db_task)
        return db_task
    
def get_all():
    with Session(engine) as session:
        return session.exec(select(Task)).all()
    
def get_by_id(id:int):
    with Session(engine) as session:
        return session.exec(select(Task).where(Task.id == id))