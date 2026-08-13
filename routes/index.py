from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter()

# Connect HTML file to the server
@router.get('/')
def root():
    return FileResponse("index.html")