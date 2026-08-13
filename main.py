from sqlmodel import SQLModel
from fastapi import FastAPI
from routes import index, agents, tasks, voicecommand
from database import engine

app = FastAPI()

app.include_router(index.router)
app.include_router(agents.router)
app.include_router(tasks.router)
app.include_router(voicecommand.router)

SQLModel.metadata.create_all(engine)
    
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