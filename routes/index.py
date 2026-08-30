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