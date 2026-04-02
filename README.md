# NLP-Augmented Semantic E-Commerce Engine

A production-grade hybrid search system that combines **Natural Language Processing (NLP)**, **Fuzzy Logic**, and **Deep Learning (BERT)** to deliver an intelligent product discovery experience.

## Key Features

- **Hybrid Search Engine**: Combines strict boolean filtering (Category, Brand, Price) with semantic vector ranking.
- **AI-Powered "Intent" Mapping**: Uses `all-MiniLM-L6-v2` transformers to understand synonyms (e.g., "phone" ↔ "mobile") and shopping intent (e.g., "costly" ↔ "high-price").
- **Dynamic Entity Discovery**: Zero-config catalog management. The engine automatically "learns" new brands and categories directly from your JSON data on startup.
- **Fuzzy Matching**: Robust handling of typos and informal queries using Levenshtein distance metrics.
- **Clean Architecture**: Modular FastAPI backend with decoupled services for NLP parsing and product indexing.

## Technology Stack

- **Backend**: Python 3.10+, FastAPI, Uvicorn
- **AI/ML**: Sentence-Transformers (BERT), Torch, Scikit-Learn
- **NLP/Fuzzy**: TheFuzz (FuzzyWuzzy), RegEx
- **Data Validation**: Pydantic v2
- **Frontend**: Vanilla JavaScript (ES6+), Modern CSS3 (Glassmorphism UI)

## Project Structure

```text
Ecommerce/
├── backend/
│   ├── api/             # API Router (Search & Health endpoints)
│   ├── services/        # Business logic (NLP parsing & Similarity ranking)
│   ├── tests/           # Unit and Integration tests (95% Coverage)
│   ├── data/            # JSON Product catalog
│   ├── requirements.txt # Python dependencies
│   └── main.py          # Framework entry & static file mounting
├── frontend/            # Vanilla JS/CSS/HTML user interface
├── .env.example         # Template for environment variables (HF_TOKEN)
├── .env                 # (Local) Private configuration
└── venv/                # Isolated Python environment
```

## Quick Start

### 1. Environment Setup
```bash
# Initialize virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Configuration (`.env`)
Create a `.env` file in the root directory by copying the example file:
```bash
cp .env.example .env
```
Open `.env` and replace `hf_your_token_here` with your real Hugging Face Hub token to avoid rate limits and warnings.
*(Get token from [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens))*

### 3. Launch the Engine
```bash
python3 backend/main.py
```
The server will start on `http://localhost:8000`.

## How Search Works (The AI Pipeline)

1.  **Phase 1: Multi-Stage Extraction**: 
    - **Stage 1 (Exact)**: The `NLPExtractor` first checks for exact whole-word matches in brands and categories. This ensures 100% accuracy for direct mentions like "apple" or "mobile", regardless of sentence length.
    - **Stage 2 (Fuzzy/AI)**: If no exact match is found, the engine falls back to `WRatio` fuzzy matching (to handle typos like "fast track" ↔ "fastrack") and BERT semantic mapping (to handle synonyms like "phone" ↔ "mobile").
2.  **Phase 2: Intent Pruning**: Traditional filtering removes products that violate hard constraints (e.g., incorrect brand).
3.  **Phase 3: Semantic Ranking**: The `ProductSearcher` calculates the cosine similarity between the query's vector and the product catalog.
4.  **Phase 4: Confidence Thresholding**: Only results with a similarity score > 0.25 are returned, ensuring high-quality matches even for broad queries.

## Example API Call
```bash
curl -X 'GET' \
  'http://localhost:8000/api/search?query=premium%20apple%20watch%20under%2050k' \
  -H 'accept: application/json'
```

## Professional Standards & Safety
- **Validation**: All inputs are sanitized and validated via Pydantic to prevent injection and runtime errors.
- **Dynamic Indexing**: Embeddings are re-computed only when data changes are detected, optimizing memory usage.
