import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.api.health import router as health_router

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Financial Earnings Call Analyzer API",
    description="RAG-powered analysis for corporate quarterly earnings call transcripts",
    version="0.1.0",
)

# CORS Middleware setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(health_router, prefix="/api/v1", tags=["Health"])


@app.get("/")
def read_root():
    return {
        "app": "Financial Earnings Call Analyzer",
        "status": "running",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
