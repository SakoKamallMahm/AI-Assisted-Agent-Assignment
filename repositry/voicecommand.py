from fastapi import UploadFile, HTTPException, status
from faster_whisper import WhisperModel
from pydantic import ValidationError
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError
import shutil, os, logging
from models import Agent, Task, AgentStatus, TaskStatus, AgentRole
from schemas import Intent
from repositry import extraction
import asyncio
from repositry.work import (
    sales_agent,
    inventory_agent,
    support_agent,
    finance_agent,
    marketing_agent,
    communicator_agent,
    it_agent
    )

logger = logging.getLogger(__name__)

TEMP_VOICE_DIR = "TempVoice"

# NOTE: We assigned the functions to "inventory" using dictionaries which helps clean the code better

AGENT_WORKERS = {
    AgentRole.INVENTORY: inventory_agent,
    AgentRole.SALES: sales_agent,
    AgentRole.SUPPORT: support_agent,
    AgentRole.FINANCE: finance_agent,
    AgentRole.MARKETING: marketing_agent,
    AgentRole.COMMUNICATOR: communicator_agent,
    AgentRole.IT : it_agent,
}

whisper_model = WhisperModel("base", device="cpu")

def verify_dir(file: UploadFile):
    try:
        os.makedirs(TEMP_VOICE_DIR, exist_ok=True)
        logger.info("Folder exists: %s", TEMP_VOICE_DIR)
    except OSError as e:
        logger.error(f"Could not create {TEMP_VOICE_DIR}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to prepare temp storage")
    temp_path = os.path.join(TEMP_VOICE_DIR, f"temp_{file.filename}")
    return temp_path

def save_file(file: UploadFile, temp_path: str):
    try:
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
            logger.info("Voice file %s saved to %s", file.filename, TEMP_VOICE_DIR)
    except OSError as e:
        logger.error(f"Failed to save {temp_path}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save uploaded audio")
    
def transcribe(file: UploadFile, temp_path: str):
    try:
        segments, _ = whisper_model.transcribe(temp_path)
        transcript = " ".join(segment.text for segment in segments)
        logger.info("Transcription for %s is complete", file.filename)
        if not transcript.strip():
            logger.error("Could not transcribe %s", file.filename)
            raise ValueError("Transcription returned empty text")
        return transcript
    except Exception as e:
        logger.error(f"Transcription failed for {temp_path}: {e}")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Could not transcribe audio")
    
async def extract(transcript):
    try:
        raw_intent = await extraction.extract_intent(transcript)
        logger.info(
            "Intent extracted: role=%s description=%s",
            raw_intent["agent_role"],
            raw_intent["description"],
        )
    except extraction.IntentServiceUnavailableError as e:
        logger.error(f"Intent service unavailable: {e}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Intent service is temporarily unavailable")
    except extraction.MalformedIntentError as e:
        logger.error(f"Intent extraction returned invalid data: {e}")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Intent service returned invalid data")
    except Exception as e:
        logger.error(f"Intent extraction failed: {e}")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Could not understand the command")
    
    try:
        intent = Intent(**raw_intent)
    except ValidationError as e:
        logger.warning("LLM returned semantically invalid intent: %s", e.errors())
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Intent did not contain valid data")
    logger.info("Intent extracted: role=%s description=%s", intent.agent_role, intent.description)
    return intent
    
async def voice_command(file: UploadFile, session: Session):
    # 1. Ensure the folder exists
    temp_path = verify_dir(file)

    # 2. Save the uploaded file
    save_file(file, temp_path)

    try:
        # 3. Transcribe
        transcript = await asyncio.to_thread(transcribe, file, temp_path)

        # 4. Extract intent
        intent = await extract(transcript)

        # 5. Assign the agent and create the task
        try:
            return await dispatcher(intent, transcript, session)
        except Exception as e:
            logger.error(f"Database error creating task: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save task")
    finally:
        # 6. Always clean up the temp file, whether we succeeded or crashed above
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                logger.info(f"Cleaned up {temp_path}")
            except OSError as e:
                logger.warning(f"Failed to delete temp file {temp_path}: {e}")

async def dispatcher(intent: Intent, transcript: str, session: Session):
    agent = session.exec(select(Agent).where(Agent.role == intent.agent_role)).first()
    task = Task(description=intent.description, agent_id=agent.id if agent else None)
    if agent:
        agent.status = AgentStatus.BUSY
        task.status = TaskStatus.IN_PROGRESS
        session.add(agent)
    try:
        session.add(task)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    if agent:
        session.refresh(agent)
    session.refresh(task)
    if agent:
        agent_id = agent.id
        task_id = task.id
        if agent_id is None or task_id is None:
            logger.warning("Agent or task id missing; skipping worker dispatch")
        else:
            worker = AGENT_WORKERS.get(intent.agent_role)
            if worker:
                logger.info("Selected worker %s for role %s", worker.__name__, intent.agent_role)
                asyncio.create_task(worker(task.description, agent_id, task_id, session))
            else:
                logger.info(f"No worker configured for agent role: {intent.agent_role}")
    return {"transcript": transcript, "intent": intent.model_dump(), "task_created": task}