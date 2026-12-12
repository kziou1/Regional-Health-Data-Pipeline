import pytest
from datahunt.other_api import fetch_who_life_expectancy

def test_who_api_schema():
    """Verifies the WHO API returns the expected tidy format."""
    df = fetch_who_life_expectancy()
    assert not df.empty, "WHO DataFrame should not be empty"
    expected_cols = {"geo", "year", "life_expectancy"}
    assert expected_cols.issubset(df.columns), f"Missing columns in WHO data. Expected: {expected_cols}"