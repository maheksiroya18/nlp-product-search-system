import pytest
import os
import sys

# Ensure backend folder is in path for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.nlp import NLPExtractor

@pytest.fixture
def extractor():
    """Create NLPExtractor instance with demo brands and categories."""
    mock_products = [
        {"brand": "Apple", "category": "Mobile"},
        {"brand": "Samsung", "category": "Mobile"},
        {"brand": "Fastrack", "category": "Smart Watch"},
        {"brand": "Titan", "category": "Smart Watch"},
        {"brand": "Zara", "category": "Women Tops"}
    ]
    return NLPExtractor(products=mock_products)

def test_brand_detection_in_long_sentence(extractor):
    """Test 'apple' is detected even in a long query."""
    query = "i want to buy apple black mobile above 5000"
    filters = extractor.extract(query)
    assert filters.brand == "apple"
    assert filters.category == "mobile"

def test_fuzzy_brand_matching_with_spaces(extractor):
    """Test 'fast track' maps to 'fastrack' correctly."""
    query = "i want a fast track smart watch"
    filters = extractor.extract(query)
    assert filters.brand == "fastrack"

def test_fuzzy_brand_matching_with_typo(extractor):
    """Test 'dfatrack' (common typo) maps to 'fastrack' correctly."""
    query = "dfatrack watch"
    filters = extractor.extract(query)
    assert filters.brand == "fastrack"

def test_category_detection_in_long_sentence(extractor):
    """Test 'mobile' is detected even if semantic score is low due to query length."""
    query = "i want to buy samsung black mobile under 10000"
    filters = extractor.extract(query)
    assert filters.category == "mobile"
    assert filters.brand == "samsung"

def test_semantic_category_fallback(extractor):
    """Test synonyms like 'phone' map to 'mobile' via AI."""
    query = "apple phone"
    filters = extractor.extract(query)
    # The exact word match fails for 'phone', so it should fallback to semantic search
    assert filters.category == "mobile"
    assert filters.brand == "apple"
