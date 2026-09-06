from fastapi import HTTPException, status
from models import Task, TaskCreate
from sqlmodel import Session, select
from database import engine
from repositry import voicecommand
import logging

logger = logging.getLogger(__name__)

async def create(task: TaskCreate):
    # IMPORTANT: extract_intent() returns a raw dict; dispatcher expects a validated Intent model.
    intent = await voicecommand.extract(task.description)
    logger.info("Task created")
    result = await voicecommand.dispatcher(intent, task.description)
    return result["task_created"]
    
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