from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.rag.retriever import TranscriptRetriever
from app.api.qa import SourceItem

router = APIRouter()


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query string")
    ticker: Optional[str] = Field(None, description="Optional stock ticker filter")
    quarter: Optional[str] = Field(None, description="Optional quarter filter")
    year: Optional[int] = Field(None, description="Optional year filter")
    top_k: int = Field(4, ge=1, le=10, description="Top K results")


class SearchResponse(BaseModel):
    query: str
    results: List[SourceItem]
    result_count: int


@router.post("/search", response_model=SearchResponse)
def debug_retrieval(request: SearchRequest) -> SearchResponse:
    """
    Retrieval Debug Endpoint:
    Performs similarity search against ChromaDB vector store without invoking the LLM.
    Useful for testing retrieval quality and metadata filtering.
    """
    if not request.query or not request.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query parameter cannot be empty."
        )

    try:
        retriever = TranscriptRetriever()
        results = retriever.retrieve(
            query=request.query,
            ticker=request.ticker,
            quarter=request.quarter,
            year=request.year,
            top_k=request.top_k
        )
        return SearchResponse(
            query=request.query,
            results=[SourceItem(**item) for item in results],
            result_count=len(results)
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Retrieval error: {str(e)}")
