import json
import os
from typing import List, Dict, Any, Optional
from services.filters import SearchFilters

try:
    from sentence_transformers import SentenceTransformer, util
    import torch
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False

class ProductSearcher:
    def __init__(self, data_file: str):
        self.data_file = data_file
        self.products = self._load_data()
        
        # Initialize Semantic Model if available
        if SEMANTIC_AVAILABLE:
            print("INFO: Initializing Semantic Model (this may take a moment)...")
            # Using a lightweight model for speed
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            self._prepare_embeddings()
        else:
            print("WARNING: Semantic Search NOT available. Run 'pip install sentence-transformers'.")

    def _prepare_embeddings(self):
        """Prepare searchable text for each product and compute embeddings."""
        texts = []
        for p in self.products:
            # Combine relevant fields for semantic context
            combined_text = f"{p.get('name', '')} {p.get('brand', '')} {p.get('category', '')} {p.get('description', '')}"
            texts.append(combined_text)
        
        self.embeddings = self.model.encode(texts, convert_to_tensor=True)

    def _load_data(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.data_file):
            print(f"DEBUG: Data file not found at {self.data_file}")
            return []
        with open(self.data_file, 'r') as f:
            return json.load(f)

    def search(self, filters: SearchFilters, raw_query: str = "") -> List[Dict[str, Any]]:
        results = self.products

        # 1. Broad Filtering (Category, Brand, Color, Price)
        if filters.category:
            results = [p for p in results if filters.category in p.get('category', '').lower()]

        if filters.brand:
            results = [p for p in results if filters.brand in p.get('brand', '').lower()]

        if filters.color:
            results = [p for p in results if filters.color in p.get('color', '').lower()]

        if filters.price_min is not None:
            results = [p for p in results if p.get('price', 0) >= filters.price_min]

        if filters.price_max is not None:
            results = [p for p in results if p.get('price', 0) <= filters.price_max]

        # 2. Semantic Ranking (if raw_query is provided and SEMANTIC_AVAILABLE)
        if SEMANTIC_AVAILABLE and raw_query.strip() and results:
            print(f"DEBUG: Performing semantic ranking for query: '{raw_query}'")
            
            # Encode query
            query_embedding = self.model.encode(raw_query, convert_to_tensor=True)
            
            # Compute scores for ALL products
            cosine_scores = util.cos_sim(query_embedding, self.embeddings)[0]
            
            # Attach score to all products
            for i, p in enumerate(self.products):
                p['score'] = float(cosine_scores[i])
            
            # 3. Apply Similarity Threshold
            # If no strict filters (like Brand/Category) were found by NLP, 
            # we filter by semantic score to remove totally unrelated items.
            SIMILARITY_THRESHOLD = 0.25
            
            # We only filter by threshold if we didn't extract a hard category/brand
            if not filters.category and not filters.brand:
                results = [p for p in results if p.get('score', 0) >= SIMILARITY_THRESHOLD]

            # Final result is filtered 'results' sorted by score
            results.sort(key=lambda x: x.get('score', 0), reverse=True)
            if results:
                print(f"DEBUG: Top result '{results[0]['name']}' with score {results[0].get('score', 0)}")


        # 4. Traditional Sorting (Overrides semantic if specified)
        if filters.sort_by == "price_asc":
            results.sort(key=lambda x: x.get('price', 0))
        elif filters.sort_by == "price_desc":
            results.sort(key=lambda x: x.get('price', 0), reverse=True)

        return results
