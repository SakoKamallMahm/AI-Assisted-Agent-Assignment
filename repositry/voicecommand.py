from fastapi import UploadFile, HTTPException
from faster_whisper import WhisperModel
from sqlmodel import Session, select
import shutil, os, logging
from database import engine
from models import Agent, Task
from repositry import extraction

TEMP_VOICE_DIR = "TempVoice"

logger = logging.getLogger(__name__)
whisper_model = WhisperModel("base", device="cpu")

def voice_command(file: UploadFile):
    # 1. Ensure the folder exists
    try:
        os.makedirs(TEMP_VOICE_DIR, exist_ok=True)
    except OSError as e:
        logger.error(f"Could not create {TEMP_VOICE_DIR}: {e}")
        raise HTTPException(status_code=500, detail="Failed to prepare temp storage")

    temp_path = os.path.join(TEMP_VOICE_DIR, f"temp_{file.filename}")

    # 2. Save the uploaded file
    try:
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except OSError as e:
        logger.error(f"Failed to save {temp_path}: {e}")
        raise HTTPException(status_code=500, detail="Failed to save uploaded audio")

    try:
        # 3. Transcribe
        try:
            segments, _ = whisper_model.transcribe(temp_path)
            transcript = " ".join(segment.text for segment in segments)
            if not transcript.strip():
                raise ValueError("Transcription returned empty text")
        except Exception as e:
            logger.error(f"Transcription failed for {temp_path}: {e}")
            raise HTTPException(status_code=422, detail="Could not transcribe audio")

        # 4. Extract intent
        try:
            intent = extraction.extract_intent(transcript)
        except Exception as e:
            logger.error(f"Intent extraction failed: {e}")
            raise HTTPException(status_code=502, detail="Could not understand the command")

        # 5. Assign the agent and create the task
        try:
            with Session(engine) as session:
                agent = session.exec(select(Agent).where(Agent.role == intent["agent_role"])).first()
                task = Task(description=intent["description"], agent_id=agent.id if agent else None)
                session.add(task)
                session.commit()
                session.refresh(task)
                return {"transcript": transcript, "intent": intent, "task_created": task}
        except Exception as e:
            logger.error(f"Database error creating task: {e}")
            raise HTTPException(status_code=500, detail="Failed to save task")

    finally:
        # 6. Always clean up the temp file, whether we succeeded or crashed above
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                logger.info(f"Cleaned up {temp_path}")
            except OSError as e:
                logger.warning(f"Failed to delete temp file {temp_path}: {e}")