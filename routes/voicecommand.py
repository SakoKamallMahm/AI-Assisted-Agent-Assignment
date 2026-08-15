from fastapi import APIRouter, UploadFile
from repositry import voicecommand

router = APIRouter(
    prefix='/voice-command'
)

@router.post('/', tags=["Voice Command"])
async def voice_command(file: UploadFile):
    return await voicecommand.voice_command(file)