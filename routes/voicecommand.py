from fastapi import APIRouter, UploadFile
from repositry import voicecommand
from decorator import log_async_call

router = APIRouter(
    prefix='/voice-command'
)

@router.post('/', tags=["Voice Command"])
@log_async_call
async def voice_command(file: UploadFile):
    return await voicecommand.voice_command(file)

# NOTE: This just means:
#       voice_command = router.post("/")(log_call(voice_command))
#       The inner decorator, closest to the function, runs first.