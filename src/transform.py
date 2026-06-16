import logging
import pandas as pd
import numpy as np
from typing import Tuple
from src.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)


def clean_string(s):
    if pd.isna(s):
        return None
    s = str(s).strip()
    return s if s == s.upper() else s.title()


def extract_duration(duration_str: str) -> Tuple[int, str]:
    """Return duration integer and unit (e.g., 90, 'min' or 3, 'seasons')."""
    if pd.isna(duration_str):
        return None, None
    parts = str(duration_str).split()
    try:
        val = int(parts[0])
        unit = parts[1] if len(parts) > 1 else None
        return val, unit
    except Exception:
        return None, None


def transform(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Starting transform on dataframe with %d rows", len(df))

    # Record initial metrics
    initial_rows = len(df)
    initial_columns = df.shape[1]

    # Standardize column names early
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]

    # Drop exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    duplicates_removed = before - len(df)
    logger.info("Dropped %d duplicate rows", duplicates_removed)

    # Handle nulls for key columns with safe defaults
    if 'country' in df.columns:
        df['country'] = df['country'].fillna('Unknown')
    if 'director' in df.columns:
        df['director'] = df['director'].fillna('Unknown')

    # Standardize text columns
    text_cols = ['title', 'director', 'cast', 'country', 'listed_in', 'description']
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].where(df[col].notna(), None)
            df[col] = df[col].astype(object).apply(lambda x: clean_string(x) if x is not None else None)

    # Convert date_added to datetime
    if 'date_added' in df.columns:
        df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
        df['year_added'] = df['date_added'].dt.year

    # Duration parsing
    if 'duration' in df.columns:
        durations = df['duration'].apply(lambda x: extract_duration(x))
        df['duration_value'] = durations.apply(lambda x: x[0] if x is not None else None)
        df['duration_unit'] = durations.apply(lambda x: x[1] if x is not None else None)

    # Create is_movie boolean
    if 'type' in df.columns:
        df['is_movie'] = df['type'].astype(str).str.lower() == 'movie'

    # Data quality checks
    checks = {}
    if 'show_id' in df.columns:
        dup_count = df['show_id'].duplicated().sum()
        checks['duplicate_show_id'] = int(dup_count)

    nulls = (df.isna().mean() * 100).round(2).to_dict()
    checks['null_percent'] = nulls
    checks['initial_rows'] = int(initial_rows)
    checks['final_rows'] = int(len(df))
    checks['duplicates_removed'] = int(duplicates_removed)

    logger.info("Transform checks summary: %s", {k: checks[k] for k in ['initial_rows','final_rows','duplicates_removed']})
    logger.debug("Null percent per column: %s", nulls)
    return df


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    sample = pd.DataFrame({'show_id': ['s1', 's2', 's2'], 'title': [' a', 'b', 'b'], 'duration': ['90 min', '2 Seasons', None]})
    out = transform(sample)
    print(out)
