import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.api.health import router as health_router
from app.api.ingest import router as ingest_router
from app.api.vector_store import router as vector_store_router
from app.api.qa import router as qa_router
from app.api.search import router as search_router

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Financial Earnings Call Analyzer API",
    description="RAG-powered analysis for corporate quarterly earnings call transcripts",
    version="0.3.0",
)

# CORS Middleware setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(health_router, prefix="/api/v1", tags=["Health"])
app.include_router(ingest_router, prefix="/api/v1", tags=["Ingestion"])
app.include_router(vector_store_router, prefix="/api/v1", tags=["Vector Store"])
app.include_router(qa_router, prefix="/api/v1", tags=["Q&A"])
app.include_router(search_router, prefix="/api/v1", tags=["Search"])


@app.get("/")
def read_root():
    return {
        "app": "Financial Earnings Call Analyzer",
        "status": "running",
        "docs": "/docs",
        "health": "/api/v1/health",
        "vector_store_status": "/api/v1/vector-store/status",
        "qa_endpoint": "/api/v1/qa",
        "search_endpoint": "/api/v1/search"
    }
