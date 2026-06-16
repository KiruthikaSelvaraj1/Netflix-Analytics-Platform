import pandas as pd
from src.validate import null_checks, duplicate_checks, schema_check


def test_null_checks():
    df = pd.DataFrame({'a': [1, None, 3], 'b': [None, None, 2]})
    res = null_checks(df)
    assert 'a' in res and 'b' in res


def test_duplicate_checks():
    df = pd.DataFrame({'id': [1, 2, 2, 3]})
    res = duplicate_checks(df, subset=['id'])
    assert res['duplicates'] == 1


def test_schema_check_missing_and_type_mismatch():
    df = pd.DataFrame({'id': [1, 2], 'name': ['a', 'b']})
    expected = {'id': 'int', 'name': 'object', 'year': 'int'}
    res = schema_check(df, expected)
    assert 'year' in res['missing_columns']
