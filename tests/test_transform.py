import pandas as pd
from src.transform import transform


def test_transform_basic():
    df = pd.DataFrame([
        {'show_id':'s1','type':'Movie','title':'a','duration':'90 min','date_added':'January 1, 2020'},
        {'show_id':'s2','type':'TV Show','title':'b','duration':'2 Seasons','date_added':'February 1, 2020'},
        {'show_id':'s2','type':'TV Show','title':'b','duration':'2 Seasons','date_added':'February 1, 2020'}
    ])
    out = transform(df)
    # duplicates removed
    assert out['show_id'].nunique() == 2
    assert 'duration_value' in out.columns
    assert 'year_added' in out.columns
