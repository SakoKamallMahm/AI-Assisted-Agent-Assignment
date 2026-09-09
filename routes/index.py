from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from authentication.dependencies import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Connect HTML file to the server
@router.get('/')
def root():
    return FileResponse("index.html")

@router.get('/login.html')
def login_page():
    return FileResponse("login.html")

@router.get('/agent.html')
def agent_page():
    return FileResponse("agent.html")

@router.get('/task.html')
def task_page():
    return FileResponse("task.html")

@router.get('/sessions.html')
def sessions_page():
    return FileResponse("sessions.html")