from fastapi import APIRouter
from models import TaskCreate, TaskRead
from repositry import tasks

router = APIRouter(
    prefix='/tasks',
    tags=['Tasks']
)

# Manually create tasks through docs
@router.post("/", tags=['Tasks'], response_model=TaskRead)
def create_task(task: TaskCreate):
    return tasks.create(task)

# Retrieve all tasks
@router.get("/", tags=['Tasks'])
def get_all_tasks():
    return tasks.get_all()
    
# Retrieve task by ID
@router.get("/{id}", tags=['Tasks'])
def get_task_by_id(id:int):
    return tasks.get_by_id(id)