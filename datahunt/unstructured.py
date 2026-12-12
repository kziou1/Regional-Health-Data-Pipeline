import json
import xml.etree.ElementTree as ET
import pandas as pd
from datahunt.fetch import fetch

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

def fetch_pubmed_abstracts(query: str = "healthcare infrastructure mortality europe", max_results: int = 50) -> pd.DataFrame:
    """
    Fetch unstructured medical abstracts from PubMed matching the regional health theme.
    Returns a DataFrame containing the PubMed ID and raw abstract text.
    """
    # Step 1: Search for document IDs (PMIDs) matching our query
    search_params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": str(max_results)
    }
    
    search_cache_path = fetch(
        url=ESEARCH_URL,
        params=search_params,
        licence="NCBI E-utilities; abstracts may be copyrighted"
    )
    
    # Parse the JSON search results to extract the ID list
    search_data = json.loads(search_cache_path.read_bytes())
    pmids = search_data.get("esearchresult", {}).get("idlist", [])
    
    if not pmids:
        print("No papers found for the given query.")
        return pd.DataFrame(columns=["pmid", "abstract"])

    # Step 2: Fetch the actual XML documents for those specific IDs
    records = []
    chunk_size = 100

    for i in range(0, len(pmids), chunk_size):
        chunk = pmids[i:i + chunk_size]
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(chunk),
            "retmode": "xml"
        }

        fetch_cache_path = fetch(
            url=EFETCH_URL,
            params=fetch_params,
            licence="NCBI E-utilities; abstracts may be copyrighted"
        )

        # Parse XML for this chunk
        tree = ET.fromstring(fetch_cache_path.read_bytes())
        for article in tree.findall(".//PubmedArticle"):
            pmid = article.findtext(".//PMID")
            abstract_nodes = article.findall(".//AbstractText")
            if abstract_nodes:
                full_abstract = " ".join([node.text for node in abstract_nodes if node.text])
                records.append({"pmid": pmid, "abstract": full_abstract})

    return pd.DataFrame(records)

if __name__ == "__main__":
    print("Fetching PubMed abstracts...")
    df_text = fetch_pubmed_abstracts()
    print(f"\nSuccessfully extracted {len(df_text)} unstructured abstracts.")
    print(df_text.head())