import pytest
from datahunt.unstructured import fetch_pubmed_abstracts

def test_pubmed_unstructured_schema():
    """Verifies the PubMed unstructured extraction returns text data."""
    # Use max_results=2 to keep the test extremely fast
    df = fetch_pubmed_abstracts(max_results=2)
    assert not df.empty, "PubMed DataFrame should not be empty"
    assert "pmid" in df.columns, "Missing 'pmid' column"
    assert "abstract" in df.columns, "Missing 'abstract' column"
    assert len(df) <= 2, "Returned more results than max_results"