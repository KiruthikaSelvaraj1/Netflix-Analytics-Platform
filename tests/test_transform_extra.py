import pandas as pd
from src.transform import transform


def test_transform_duplicates_removed_and_duration_parsed():
    df = pd.DataFrame([
        {'show_id': 's1', 'type': 'Movie', 'title': 'a', 'duration': '90 min', 'date_added': 'January 1, 2020'},
        {'show_id': 's2', 'type': 'TV Show', 'title': 'b', 'duration': '2 Seasons', 'date_added': 'February 1, 2020'},
        {'show_id': 's2', 'type': 'TV Show', 'title': 'b', 'duration': '2 Seasons', 'date_added': 'February 1, 2020'}
    ])
    out = transform(df)
    assert out['show_id'].nunique() == 2
    assert 'duration_value' in out.columns and out['duration_value'].notna().any()


def test_transform_handles_missing_columns_gracefully():
    df = pd.DataFrame({'foo': [1, 2, 3]})
    out = transform(df)
    assert 'foo' in out.columns
