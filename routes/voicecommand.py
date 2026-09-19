from fastapi import APIRouter, UploadFile, File, Depends
from repositry import voicecommand
from decorator import log_async_call
from authentication.dependencies import get_current_user, verify_csrf
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix='/voice-command'
)

@router.post('/', tags=["Voice Command"])
@log_async_call
async def voice_command(file: UploadFile = File(...), current_user: dict = Depends(get_current_user), _: None = Depends(verify_csrf)):
    logger.info(f"Voice command submitted by user: {current_user['username']}")
    return await voicecommand.voice_command(file)

# NOTE: This just means:
#       voice_command = router.post("/")(log_call(voice_command))
#       The inner decorator, closest to the function, runs first.