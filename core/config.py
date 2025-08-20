# core/config.py
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
import os

# Resolve project root independent of current working directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOTENV_PATH = PROJECT_ROOT / ".env"

# Load .env explicitly (silent=True so it won't crash if missing)
load_dotenv(DOTENV_PATH, override=False)

# Optional: allow picking up Streamlit secrets if present
# (does nothing if streamlit not imported / not running)
try:
    import streamlit as st  # type: ignore
    if "OPENAI_API_KEY" in st.secrets:
        os.environ.setdefault("OPENAI_API_KEY", st.secrets["OPENAI_API_KEY"])
    if "GOOGLE_SERVICE_ACCOUNT_JSON_B64" in st.secrets:
        os.environ.setdefault(
            "GOOGLE_SERVICE_ACCOUNT_JSON_B64",
            st.secrets["GOOGLE_SERVICE_ACCOUNT_JSON_B64"],
        )
except Exception:
    pass

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    GOOGLE_SERVICE_ACCOUNT_JSON_B64: Optional[str] = None
    APP_ENV: str = "dev"

    # pydantic-settings loads env again from an absolute path
    model_config = SettingsConfigDict(
        env_file=str(DOTENV_PATH),
        extra="allow",
    )

settings = Settings()
