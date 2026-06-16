import os
import logging
import pandas as pd
from src.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)


def extract_csv(path: str) -> pd.DataFrame:
    """Load CSV into a DataFrame with basic validation and light profiling."""
    logger.info("Starting extraction from %s", path)
    if not os.path.exists(path):
        logger.error("File not found: %s", path)
        raise FileNotFoundError(f"CSV file not found: {path}")

    df = pd.read_csv(path)
    logger.info("Extracted %d rows and %d columns", df.shape[0], df.shape[1])

    # quick raw data preview logging
    logger.debug("Columns: %s", list(df.columns))
    logger.debug("Sample rows:\n%s", df.head(5).to_csv(index=False))
    return df


if __name__ == "__main__":
    # Defaults: dataset placed in csv_files folder per instructions
    default_path = os.path.join(os.path.dirname(__file__), '..', 'csv_files', 'netflix_titles.csv')
    default_path = os.path.abspath(default_path)
    df = extract_csv(default_path)
    print(df.head())
