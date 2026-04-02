from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Imports from modular services
from api.search_routes import router as search_router

app = FastAPI(title="NLP Search Engine", description="Natural language product search system.")

@app.get("/health")
async def health_check():
    """Service health check endpoint."""
    return {"status": "ok", "message": "Search Engine is active"}

# Register API Router with prefix
app.include_router(search_router)

# Serve Frontend Assets
# We mount "/" to the static directory with html=True so it automatically serves index.html
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
