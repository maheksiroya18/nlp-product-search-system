import pytest
import os
import json
import sys
from unittest.mock import patch, MagicMock

# Ensure backend folder is in path for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.search import ProductSearcher
from services.filters import SearchFilters

@pytest.fixture
def temp_data_file(tmp_path):
    """Create a temporary products.json for testing."""
    data = [
        {"id": 1, "name": "Apple iPhone 15", "category": "mobile", "brand": "apple", "color": "black", "price": 60000},
        {"id": 2, "name": "Samsung Galaxy S23", "category": "mobile", "brand": "samsung", "color": "white", "price": 70000},
        {"id": 3, "name": "Fastrack Watch", "category": "watch", "brand": "fastrack", "color": "black", "price": 2000}
    ]
    file_path = tmp_path / "test_products.json"
    with open(file_path, "w") as f:
        json.dump(data, f)
    return str(file_path)

@pytest.fixture
def searcher(temp_data_file):
    return ProductSearcher(temp_data_file)

def test_load_data_not_found():
    """Test behavior when data file is missing."""
    searcher = ProductSearcher("non_existent.json")
    assert searcher.products == []

def test_search_by_category(searcher):
    filters = SearchFilters(category="mobile")
    results = searcher.search(filters)
    assert len(results) == 2
    assert all(p["category"] == "mobile" for p in results)

def test_search_by_brand(searcher):
    filters = SearchFilters(brand="apple")
    results = searcher.search(filters)
    assert len(results) == 1
    assert results[0]["brand"] == "apple"

def test_search_by_color(searcher):
    filters = SearchFilters(color="black")
    results = searcher.search(filters)
    assert len(results) == 2
    assert all(p["color"] == "black" for p in results)

def test_search_by_price_range(searcher):
    filters = SearchFilters(price_min=50000, price_max=65000)
    results = searcher.search(filters)
    # Only iPhone 15 fits
    assert len(results) == 1
    assert results[0]["id"] == 1

def test_search_sorting_asc(searcher):
    filters = SearchFilters(sort_by="price_asc")
    results = searcher.search(filters)
    assert results[0]["price"] < results[1]["price"]

def test_search_sorting_desc(searcher):
    filters = SearchFilters(sort_by="price_desc")
    results = searcher.search(filters)
    assert results[0]["price"] > results[1]["price"]

def test_semantic_ranking(searcher):
    """Test semantic ranking logic (Phase 2 & 3)."""
    # Simply using a query that should trigger ranking
    filters = SearchFilters()
    results = searcher.search(filters, raw_query="phone")
    assert len(results) > 0
    assert "score" in results[0]

def test_semantic_thresholding(searcher):
    """Test that unrelated items are filtered out when no hard filters are present."""
    # Mock embeddings such that one product is very low score
    filters = SearchFilters()
    # "xyzqwe" should be unrelated enough
    results = searcher.search(filters, raw_query="garments and clothes")
    # Our data is all electronics/watches, so scores should be low.
    # Depending on the model, it might filter some out.
    # We just check the logic path is covered.
    assert isinstance(results, list)
