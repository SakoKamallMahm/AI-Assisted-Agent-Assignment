from pathlib import Path
from typing import Generator
from sqlmodel import create_engine, Session

DATABASE_PATH = Path(__file__).resolve().parent / "database" / "data.db"

engine = create_engine(f"sqlite:///{DATABASE_PATH.as_posix()}")

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session