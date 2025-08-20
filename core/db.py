# core/db.py
import os
from pathlib import Path
from sqlmodel import SQLModel, create_engine, Session

# Resolve project root from *this* file, not the working directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "app.db"
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})

def init_db() -> None:
    # ensure models are imported
    import core.models  # <-- absolute import
    SQLModel.metadata.create_all(engine)

def get_session() -> Session:
    return Session(engine)
