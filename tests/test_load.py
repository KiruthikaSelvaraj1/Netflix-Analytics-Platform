import pandas as pd
from sqlalchemy import create_engine
from src.load import load_dataframe, preview_loaded_table


def test_load_into_sqlite_in_memory():
    engine = create_engine('sqlite:///:memory:', future=True)
    df = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
    load_dataframe(engine, df, 'test_table', if_exists='replace')
    preview = preview_loaded_table(engine, 'test_table', limit=2)
    assert len(preview) == 2
    assert preview[0]['a'] == 1
