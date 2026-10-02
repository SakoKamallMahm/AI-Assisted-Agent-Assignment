from fastapi import HTTPException, status
from models import Task, TaskCreate
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError
from repositry import voicecommand
import logging

logger = logging.getLogger(__name__)

async def create(task: TaskCreate, session: Session):
    # IMPORTANT: extract_intent() returns a raw dict; dispatcher expects a validated Intent model.
    intent = await voicecommand.extract(task.description)
    logger.info("Task created")
    result = await voicecommand.dispatcher(intent, task.description, session)
    return result["task_created"]
    
def get_all(session: Session):
    return session.exec(select(Task)).all()
    
def get_by_id(id:int, session: Session):
    return session.exec(select(Task).where(Task.id == id)).first()
    
def delete(id: int, session: Session):
    task = session.exec(select(Task).where(Task.id==id)).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task with id {id} not found!")
    try:
        session.delete(task)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    return {"detail":f"Task with id {id} successfully deleted"}