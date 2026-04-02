from services.nlp import NLPExtractor
from services.filters import SearchFilters

def test_nlp_extraction():
    mock_products = [
        {"brand": "Apple", "category": "Mobile"},
        {"brand": "Samsung", "category": "Mobile"},
        {"brand": "Fastrack", "category": "Smart Watch"}
    ]
    extractor = NLPExtractor(products=mock_products)
    
    # Test case 1
    filters = extractor.extract("apple black mobile under 5000")
    assert filters.brand == "apple"
    assert filters.color == "black"
    assert filters.category == "mobile"
    assert filters.price_max == 5000.0

    # Test case 2
    filters = extractor.extract("fastrack smart watch under 5k")
    assert filters.brand == "fastrack"
    assert filters.category == "smart watch"
    assert filters.price_max == 5000.0

    # Test case 3
    filters = extractor.extract("cheapest samsung")
    assert filters.brand == "samsung"
    assert filters.sort_by == "price_asc"

    print("✅ All NLP test cases passed!")

if __name__ == "__main__":
    test_nlp_extraction()
