from typing import Optional
from pydantic import BaseModel

class SearchFilters(BaseModel):
    category: Optional[str] = None
    brand: Optional[str] = None
    color: Optional[str] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    sort_by: Optional[str] = None  # e.g., 'price_asc' for cheapest
