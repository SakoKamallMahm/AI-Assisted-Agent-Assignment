from pathlib import Path

from sqlmodel import create_engine

DATABASE_PATH = Path(__file__).resolve().parent / "database" / "data.db"

engine = create_engine(f"sqlite:///{DATABASE_PATH.as_posix()}")
