import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Load .env if present
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("DATA_DIR", PROJECT_ROOT / "data"))
RAW_DIR = Path(os.getenv("RAW_DIR", DATA_DIR / "raw"))
DB_PATH = Path(os.getenv("DB_PATH", DATA_DIR / "db" / "samarth.db"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
DATA_GOV_API_KEY = os.getenv("DATA_GOV_API_KEY", "")
CKAN_BASE_URL = os.getenv("CKAN_BASE_URL", "https://demo.ckan.org/api/3")

RAW_DIR.mkdir(parents=True, exist_ok=True)
(DB_PATH.parent).mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class DatasetAllowlist:
    # CKAN dataset identifiers to ingest for MVP
    crop_production_search: str = "crop production state"  # heuristic search term
    rainfall_search: str = "rainfall state monthly"  # heuristic search term


ALLOWLIST = DatasetAllowlist()
