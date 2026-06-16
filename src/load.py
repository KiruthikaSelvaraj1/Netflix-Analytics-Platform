
import logging
import os
import re
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from dotenv import load_dotenv
from src.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)


def get_engine_from_env() -> Engine:
    load_dotenv()
    host = os.getenv('DB_HOST', 'localhost')
    port = os.getenv('DB_PORT', '5432')
    db = os.getenv('DB_NAME', 'netflix_db')
    user = os.getenv('DB_USER', 'postgres')
    pw = os.getenv('DB_PASSWORD', '')
    conn_str = f'postgresql+psycopg2://{user}:{pw}@{host}:{port}/{db}'
    logger.info('Creating SQLAlchemy engine for %s:%s/%s', host, port, db)
    # Use future flag for SQLAlchemy 2.x compatibility and pre-ping to avoid stale connections
    engine = create_engine(conn_str, echo=False, future=True, pool_pre_ping=True)
    return engine


def create_table_from_sql(engine: Engine, sql_path: str):
    logger.info('Creating table(s) from %s', sql_path)
    with open(sql_path, 'r', encoding='utf-8') as f:
        sql = f.read()
    # Use exec_driver_sql to execute raw SQL scripts that may contain multiple statements
    with engine.begin() as conn:
        conn.exec_driver_sql(sql)
    logger.info('Table creation SQL executed')


def load_dataframe(engine: Engine, df, table_name: str, if_exists='replace'):
    logger.info('Loading %d rows into %s (if_exists=%s)', len(df), table_name, if_exists)
    # safe loading with chunks
    # Use a connection for SQLAlchemy 2.x compatibility
    try:
        with engine.begin() as conn:
            try:
                df.to_sql(table_name, con=conn, if_exists=if_exists, index=False, method='multi', chunksize=1000)
            except AttributeError:
                # Some SQLAlchemy 2.0 connection objects don't expose a DBAPI cursor expected by pandas
                raw_conn = engine.raw_connection()
                try:
                    df.to_sql(table_name, raw_conn, if_exists=if_exists, index=False, method='multi', chunksize=1000)
                finally:
                    raw_conn.close()
        logger.info('Load complete: %d rows into %s', len(df), table_name)
    except Exception:
        # Fallback to passing engine directly for older SQLAlchemy/pandas combos
        df.to_sql(table_name, engine, if_exists=if_exists, index=False, method='multi', chunksize=1000)
        logger.info('Load complete (fallback): %d rows into %s', len(df), table_name)


def preview_loaded_table(engine: Engine, table_name: str, limit: int = 5):
    logger.info('Previewing %s (limit %d)', table_name, limit)
    # sanitize table_name to avoid SQL injection via identifiers
    if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', table_name):
        raise ValueError('Invalid table_name: %s' % table_name)
    with engine.connect() as conn:
        res = conn.execute(text(f"SELECT * FROM {table_name} LIMIT :limit"), {'limit': limit})
        # SQLAlchemy 2.x Row objects expose a mapping via _mapping
        rows = [dict(r._mapping) for r in res]
    return rows


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    eng = get_engine_from_env()
    print(eng)
