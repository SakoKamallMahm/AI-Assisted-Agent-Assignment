from pathlib import Path
from typing import Generator
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine
from sqlmodel import create_engine, Session

DATABASE_PATH = Path(__file__).resolve().parent / "database" / "data.db"

engine = create_engine(f"sqlite:///{DATABASE_PATH.as_posix()}")


def migrate_schema(database_engine: Engine = engine) -> None:
    """Add columns introduced after the existing SQLite database was created."""
    inspector = inspect(database_engine)
    refresh_token_columns = {
        column["name"] for column in inspector.get_columns("refreshtoken")
    }
    missing_columns = {
        "user_agent": "VARCHAR NOT NULL DEFAULT ''",
        "ip_address": "VARCHAR NOT NULL DEFAULT ''",
        "created_at": "DATETIME",
    }

    with database_engine.begin() as connection:
        for name, definition in missing_columns.items():
            if name not in refresh_token_columns:
                connection.execute(
                    text(f"ALTER TABLE refreshtoken ADD COLUMN {name} {definition}")
                )
                if name == "created_at":
                    connection.execute(
                        text(
                            "UPDATE refreshtoken "
                            "SET created_at = CURRENT_TIMESTAMP "
                            "WHERE created_at IS NULL"
                        )
                    )


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session