from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Centralized configuration for the pipeline. Read from environment or sensible defaults.

    CSV_PATH will prefer `csv_files/netflix_titles.csv` if present, otherwise fall back to
    a top-level `netflix_titles.csv` file so the project runs out-of-the-box.
    """
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', '5432'))
    DB_NAME: str = os.getenv('DB_NAME', 'netflix_db')
    DB_USER: str = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', '')

    BASE_DIR = Path(__file__).resolve().parents[1]

    # Prefer csv_files copy, fallback to repo root csv
    _csv_candidate = BASE_DIR / 'csv_files' / 'netflix_titles.csv'
    _csv_fallback = BASE_DIR / 'netflix_titles.csv'
    CSV_PATH: str = os.getenv('CSV_PATH', str(_csv_candidate if _csv_candidate.exists() else _csv_fallback))

    SQL_CREATE_PATH: str = os.getenv('SQL_CREATE_PATH', str(BASE_DIR / 'sql' / 'create_tables.sql'))


config = Config()
