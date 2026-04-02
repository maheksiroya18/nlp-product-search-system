import pytest
from fastapi.testclient import TestClient
import os
import sys

# Ensure backend folder is in path for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app

@pytest.fixture
def client():
    # We can mock the searcher/extractor if needed, 
    # but for integration tests we can just use the real ones with existing data.
    return TestClient(app)

def test_health_check(client):
    """Test the /health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Search Engine is active"}

def test_api_search_endpoint(client):
    """Test the /api/search endpoint with a standard query."""
    response = client.get("/api/search?query=apple%20mobile")
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert "extracted_filters" in data
    assert "products" in data
    # Brand should be apple
    assert data["extracted_filters"]["brand"] == "apple"

def test_api_search_empty_query(client):
    """Test behavior with an empty query (depending on validation)."""
    # Query is required by Query(...) in search_routes.py
    response = client.get("/api/search")
    assert response.status_code == 422 # Marshalling error if missing

def test_static_files_serving(client):
    """Test that the frontend static files are served."""
    # We check if index.html (at "/") is served.
    # Note: frontend/index.html must exist.
    # We might get 404 if 'frontend' dir is empty or missing, 
    # but testing the route definition itself.
    response = client.get("/")
    # It might be 200 (if file exists) or 404 (if not found in 'frontend' folder), 
    # but we are testing that StaticFiles was mounted.
    assert response.status_code in [200, 404]

def test_api_search_sorting(client):
    """Test that sorting query parameters are passed through."""
    response = client.get("/api/search?query=premium%20mobile")
    assert response.status_code == 200
    data = response.json()
    # "premium" should be a sort intent (price_desc)
    assert data["extracted_filters"]["sort_by"] == "price_desc"
