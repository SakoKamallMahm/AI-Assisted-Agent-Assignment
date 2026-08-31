from fastapi import HTTPException, status
from models import Task, TaskCreate
from sqlmodel import Session, select
from database import engine
from repositry import extraction, voicecommand

async def create(task: TaskCreate):
    db_task = Task(**task.model_dump())
    with Session(engine) as session:
        session.add(db_task)
        session.commit()
        session.refresh(db_task)

    # IMPORTANT: extract_intent() returns a raw dict; dispatcher expects a validated Intent model.
    intent = await voicecommand.extract(task.description)
    print("task created")
    await voicecommand.dispatcher(intent, task.description)
    return db_task
    
def get_all():
    with Session(engine) as session:
        return session.exec(select(Task)).all()
    
def get_by_id(id:int):
    with Session(engine) as session:
        return session.exec(select(Task).where(Task.id == id)).first()
    
def delete(id: int):
    with Session(engine) as session:
        task = session.exec(select(Task).where(Task.id==id)).first()
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task with id {id} not found!")
        session.delete(task)
        session.commit()
        return {"detail":f"Task with id {id} successfully deleted"}