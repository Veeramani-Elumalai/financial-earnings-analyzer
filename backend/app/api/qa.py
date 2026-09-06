from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.rag.qa_service import QAService

router = APIRouter()


class QARequest(BaseModel):
    question: str = Field(..., min_length=2, description="Natural language question about transcript")
    ticker: Optional[str] = Field(None, description="Optional stock ticker filter (e.g. AAPL)")
    quarter: Optional[str] = Field(None, description="Optional quarter filter (e.g. Q4)")
    year: Optional[int] = Field(None, description="Optional fiscal year filter (e.g. 2023)")
    top_k: int = Field(4, ge=1, le=10, description="Top K passages to retrieve")


class SourceItem(BaseModel):
    document_id: str
    text: str
    metadata: Dict[str, Any]
    score: float


class QAResponse(BaseModel):
    question: str
    answer: str
    sources: List[SourceItem]
    retrieval_count: int
    error: Optional[str] = None


@router.post("/qa", response_model=QAResponse)
def ask_question(request: QARequest) -> QAResponse:
    """
    RAG Question-Answering Endpoint:
    1. Retrieves top_k relevant transcript passages from ChromaDB.
    2. Synthesizes a grounded financial answer using retrieved context.
    3. Returns answer + source passages & metadata citations.
    """
    if not request.question or not request.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question parameter cannot be empty."
        )

    try:
        qa_service = QAService()
        result = qa_service.answer_question(
            question=request.question,
            ticker=request.ticker,
            quarter=request.quarter,
            year=request.year,
            top_k=request.top_k
        )
        return QAResponse(**result)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"QA pipeline error: {str(e)}")
