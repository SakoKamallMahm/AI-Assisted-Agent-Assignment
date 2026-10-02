from fastapi import APIRouter, Depends
from sqlmodel import Session
from models import TaskCreate, TaskRead
from repositry import tasks
from database import get_session
from authentication.dependencies import get_current_user, verify_csrf
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix='/tasks',
    tags=['Tasks']
)

# Manually create tasks through docs
@router.post("/", tags=['Tasks'], response_model=TaskRead)
async def create_task(task: TaskCreate, current_user: dict = Depends(get_current_user), _: None = Depends(verify_csrf),
                      session: Session = Depends(get_session)):
    logger.info(f"Task manually created by user:")
    return await tasks.create(task, session)

# Retrieve all tasks
@router.get("/", tags=['Tasks'])
def get_all_tasks(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    logger.info(f"All tasks returned by user: {current_user['username']}")
    return tasks.get_all(session)
    
# Retrieve task by ID
@router.get("/{id}", tags=['Tasks'])
def get_task_by_id(id:int, current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    logger.info(f"Task with id {id} retrieved by user: {current_user['username']}")
    return tasks.get_by_id(id, session)

# Delete a task by ID
@router.delete("/{id}")
def delete_task(id: int, current_user: dict = Depends(get_current_user), _: None = Depends(verify_csrf),
                session: Session = Depends(get_session)):
    logger.info(
        f"Task with id {id} deleted by user: {current_user['username']}"
    )
    return tasks.delete(id, session)