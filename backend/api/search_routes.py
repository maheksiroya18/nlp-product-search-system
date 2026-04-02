from fastapi import APIRouter, Query, Request
from services.nlp import NLPExtractor
from services.search import ProductSearcher
import os

router = APIRouter(prefix="/api")

DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "products.json"))

# Initializing searcher and extractor
searcher = ProductSearcher(DATA_PATH)
extractor = NLPExtractor(products=searcher.products)

@router.get("/search")
async def search_endpoint(query: str = Query(..., description="The natural language query (e.g., 'apple mobile under 50k')")):
    """
    NLP-based search API.
    1. Extract filters using NLP.
    2. Search products based on extracted filters.
    3. Return structured results.
    """
    # Step 1: Extract Filters
    extracted_filters = extractor.extract(query)

    # Step 2: Product Search
    results = searcher.search(extracted_filters, query)

    return {
        "query": query,
        "extracted_filters": extracted_filters.dict(),
        "total_results": len(results),
        "products": results
    }
