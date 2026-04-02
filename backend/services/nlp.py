import re
from typing import Optional, Dict, Any, List
from .filters import SearchFilters

from thefuzz import process, fuzz
try:
    from sentence_transformers import SentenceTransformer, util
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False

class NLPExtractor:
    def __init__(self, products=None):
        # Initial entities (will be updated dynamically)
        self.brands = []
        self.categories = []
        self.category_embeddings = None
        # High-contrast sort intents for better AI distinction
        self.sort_intents = [
            "I want the cheapest, most affordable, and lowest price products.", 
            "I want the most expensive, premium, costly, and luxurious high-end products."
        ]
        self.sort_embeddings = None
        self.colors = ["black", "blue", "dark blue", "pink", "white", "silver", "gold"]
        
        # Load semantic model for intelligent mapping
        if SEMANTIC_AVAILABLE:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        if products:
            self.sync_entities(products)

    def sync_entities(self, products: List[Dict[str, Any]]):
        """Dynamically extract all unique brands and categories from the product data."""
        self.brands = list(set(p.get('brand', '').lower() for p in products if p.get('brand')))
        self.categories = list(set(p.get('category', '').lower() for p in products if p.get('category')))
        
        # Pre-compute embeddings for categories if model is available
        if SEMANTIC_AVAILABLE:
            if self.categories:
                self.category_embeddings = self.model.encode(self.categories, convert_to_tensor=True)
            self.sort_embeddings = self.model.encode(self.sort_intents, convert_to_tensor=True)
            
        print(f"DEBUG: NLP synced with {len(self.brands)} brands and {len(self.categories)} categories.")

    def extract(self, query: str) -> SearchFilters:
        query = query.lower().strip()
        filters = SearchFilters()

        # 1. Extract Brand (Robust multi-stage detection)
        if self.brands:
            # Stage 1: Absolute exact whole-word match (best for long queries)
            for brand in self.brands:
                if re.search(rf'\b{re.escape(brand)}\b', query):
                    filters.brand = brand
                    break
            
            # Stage 2: Fallback to Fuzzy matching if no exact word found
            if not filters.brand:
                best_brand, score = process.extractOne(query, self.brands, scorer=fuzz.WRatio)
                if score > 65:
                    filters.brand = best_brand
                    print(f"DEBUG: Fuzzy Brand match: {best_brand} (Score: {score})")
            else:
                print(f"DEBUG: Exact Brand match: {filters.brand}")

        # 2. Extract Category (Robust AI + Exact Match)
        if self.categories:
            # Stage 1: Exact word match (best for long queries)
            for cat in self.categories:
                if re.search(rf'\b{re.escape(cat)}\b', query):
                    filters.category = cat
                    break
            
            # Stage 2: Fallback to Semantic AI mapping (e.g., 'phone' ~ 'mobile')
            if not filters.category and SEMANTIC_AVAILABLE and self.category_embeddings is not None:
                # Map query to best category based on semantic meaning
                query_emb = self.model.encode(query, convert_to_tensor=True)
                scores = util.cos_sim(query_emb, self.category_embeddings)[0]
                
                best_idx = scores.argmax().item()
                best_score = scores[best_idx].item()
                
                # Lower threshold for synonyms (e.g., 'smartphone' vs 'mobile')
                if best_score > 0.40:
                    filters.category = self.categories[best_idx]
                    print(f"DEBUG: Semantic category match: {filters.category} (Score: {best_score:.2f})")
            
            if filters.category:
                print(f"DEBUG: Selected Category: {filters.category}")
        
        # Fallback to fuzzy matching if AI is not available (Traditional)
        elif self.categories:
            best_cat, score = process.extractOne(query, self.categories, scorer=fuzz.token_set_ratio)
            if score > 70:
                filters.category = best_cat

        # 3. Extract Color
        # Sort colors by length descending so "dark blue" matches before "blue"
        for color in sorted(self.colors, key=len, reverse=True):
            if color in query:
                filters.color = color
                break

        # 4. Extract Price Range
        # Patterns for "under 5000", "below 5k", "< 5000"
        # Support 'k' for thousands
        under_match = re.search(r'(?:under|below|less than|within|<\s*)\s*(\d+k?|(?:\d+,\d+))', query)
        if under_match:
            value_str = under_match.group(1).replace(',', '').lower()
            if 'k' in value_str:
                filters.price_max = float(value_str.replace('k', '')) * 1000
            else:
                filters.price_max = float(value_str)

        # Patterns for "above 5000", "more than 5k", "> 5000"
        above_match = re.search(r'(?:above|more than|greater than|over|>\s*)\s*(\d+k?|(?:\d+,\d+))', query)
        if above_match:
            value_str = above_match.group(1).replace(',', '').lower()
            if 'k' in value_str:
                filters.price_min = float(value_str.replace('k', '')) * 1000
            else:
                filters.price_min = float(value_str)

        # Patterns for "between 2000 and 5000"
        between_match = re.search(r'between\s*(\d+k?)\s*(?:and|to)\s*(\d+k?)', query)
        if between_match:
            v1_str = between_match.group(1).lower()
            v2_str = between_match.group(2).lower()
            
            filters.price_min = float(v1_str.replace('k', '000'))
            filters.price_max = float(v2_str.replace('k', '000'))

        # 6. Extract Sort Intent (AI Semantic matching)
        if SEMANTIC_AVAILABLE and self.sort_embeddings is not None:
            # We already have query_emb from category step or compute here
            query_emb = self.model.encode(query, convert_to_tensor=True)
            sort_scores = util.cos_sim(query_emb, self.sort_embeddings)[0]
            
            # Index 0: affordable, Index 1: premium
            best_sort_idx = sort_scores.argmax().item()
            best_sort_score = sort_scores[best_sort_idx].item()
            
            # Use a slightly more sensitive threshold for sorting intent
            if best_sort_score > 0.3:
                if best_sort_idx == 0:
                    filters.sort_by = "price_asc"
                else:
                    filters.sort_by = "price_desc"
                print(f"DEBUG: Semantic sort match: {filters.sort_by} (Score: {best_sort_score:.2f})")

        return filters
