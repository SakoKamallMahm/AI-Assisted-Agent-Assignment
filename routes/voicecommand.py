from fastapi import APIRouter, UploadFile
from repositry import voicecommand

router = APIRouter(
    prefix='/voice-command'
)

@router.post('/', tags=["Voice Command"])
def voice_command(file: UploadFile):
    return voicecommand.voice_command(file)