import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.api.health import router as health_router
from app.api.ingest import router as ingest_router
from app.api.vector_store import router as vector_store_router
from app.api.qa import router as qa_router
from app.api.search import router as search_router
from app.rag.vector_store import ChromaVectorStore
from app.services.ingestion_service import IngestionService

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure demo transcripts are indexed when starting with an empty vector store."""
    try:
        store = ChromaVectorStore()
        if store.get_status().is_empty:
            logger.info("Vector store is empty on startup; running initial transcript ingestion.")
            summary = IngestionService(vector_store=store).run_ingestion()
            logger.info(
                "Startup ingestion finished with status=%s, chunks=%s",
                summary.status,
                summary.chunks_created,
            )
    except Exception as exc:
        logger.warning("Startup transcript ingestion skipped due to error: %s", exc)
    yield


app = FastAPI(
    title="Financial Earnings Call Analyzer API",
    description="RAG-powered analysis for corporate quarterly earnings call transcripts",
    version="0.3.0",
    lifespan=lifespan,
)

# CORS Middleware setup
raw_origins = os.getenv("ALLOWED_ORIGINS", "*").strip()
allowed_origins = (
    ["*"]
    if raw_origins == "*" or not raw_origins
    else [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=(allowed_origins != ["*"]),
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
