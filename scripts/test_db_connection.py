from src.load import get_engine_from_env
import sqlalchemy as sa

try:
    engine = get_engine_from_env()
    with engine.connect() as conn:
        val = conn.execute(sa.text('SELECT 1')).scalar()
    print('OK', val)
except Exception as e:
    print('ERROR', e)
