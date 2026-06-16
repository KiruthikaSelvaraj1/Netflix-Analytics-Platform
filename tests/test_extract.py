import os
import pytest
from src.extract import extract_csv


def test_extract_happy_path():
    sample = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'csv_files', 'netflix_titles_sample.csv'))
    df = extract_csv(sample)
    assert not df.empty


def test_extract_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        extract_csv('this_file_does_not_exist.csv')
