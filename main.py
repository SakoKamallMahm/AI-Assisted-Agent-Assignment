from sqlmodel import SQLModel
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from routes import index, agents, tasks, voicecommand, auth
from database import engine, migrate_schema
from config import settings
import logging

logging.basicConfig(
    level=logging.INFO,
    # NOTE Show INFO, WARNING, ERROR, and CRITICAL. Hide DEBUG.
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    # NOTE controls how each log line looks.
)

logger = logging.getLogger(__name__)

# main.py, right after importing settings
logger.info(
    "app_starting environment=%s is_production=%s",
    settings.environment,
    settings.is_production,
)

app = FastAPI()

app.mount("/CSS", StaticFiles(directory="CSS"), name="css")
app.mount("/JS", StaticFiles(directory="JS"), name="js")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000"],  # exact origin(s), never "*", once using cookies
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(index.router)
app.include_router(agents.router)
app.include_router(tasks.router)
app.include_router(voicecommand.router)
app.include_router(auth.router)

SQLModel.metadata.create_all(engine)
migrate_schema(engine)
    
# Voice Transcription
# NOTE: with is like a try clause it handles resource cleanup, does not handle error responses
# NOTE: open is a python function that opens files
# NOTE: wb in open means write mode and binary mode so basically write binary which is good for audio
# NOTE: shutil is the Python standard library module for file operations.
#       It provides utilities such as:
#       copying files
#       moving files
#       deleting directories
#       working with file-like streams
# NOTE: segments is the actual transcription result:
# NOTE: info is metadata about the transcription run like duration, language
# NOTE: right now the HTML uses polling to update the page every 2 seconds, for real projects look into WebSockets


# NOTE: LOGGING
# What Not To Log
# Be careful not to log secrets.
# Avoid logging:
# - API keys
# - passwords
# - full auth headers
# - private customer data
# - large raw audio contents
# - huge LLM responses unless debugging
# For your project, this is okay:
# Logging answers:
# What happened?
# When did it happen?
# Which file/module did it happen in?
# Was it normal, suspicious, or an error?
# Which agent handled which task?
# Did cleanup still run?
# Which specialist failed?