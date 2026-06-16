import logging
import os
from pathlib import Path
from dotenv import load_dotenv

from src.logging_config import configure_logging
from src.extract import extract_csv
from src.transform import transform
from src.load import get_engine_from_env, create_table_from_sql, load_dataframe, preview_loaded_table

configure_logging()

logger = logging.getLogger(__name__)


def run_etl(csv_path: str, sql_create_path: str, table_name: str = 'netflix_titles'):
    logger.info('ETL started')
    df = extract_csv(csv_path)
    df_clean = transform(df)

    engine = get_engine_from_env()
    # Create tables
    if sql_create_path and os.path.exists(sql_create_path):
        create_table_from_sql(engine, sql_create_path)

    # Load data
    load_dataframe(engine, df_clean, table_name, if_exists='replace')

    # preview loaded records
    try:
        preview = preview_loaded_table(engine, table_name, limit=5)
        logger.info('Loaded table preview: %s', preview)
    except Exception as e:
        logger.warning('Could not preview loaded table: %s', e)

    logger.info('ETL finished')


if __name__ == '__main__':
    load_dotenv()
    base = Path(__file__).resolve().parents[1]
    csv_default = base / 'csv_files' / 'netflix_titles.csv'
    # fallback to top-level dataset if csv_files copy isn't present
    if not csv_default.exists():
        csv_default = base / 'netflix_titles.csv'
    sql_default = base / 'sql' / 'create_tables.sql'
    run_etl(str(csv_default), str(sql_default))
