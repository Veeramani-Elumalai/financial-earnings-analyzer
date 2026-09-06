from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TranscriptMetadata(BaseModel):
    company_name: str = Field(..., description="Full legal name of the company")
    ticker: str = Field(..., description="Stock ticker symbol (e.g. AAPL)")
    quarter: str = Field(..., description="Quarter identifier (e.g. Q4)")
    year: int = Field(..., description="Fiscal year (e.g. 2023)")
    transcript_id: str = Field(..., description="Unique identifier (e.g. AAPL_Q4_2023)")
    source: str = Field("public_transcript", description="Source of transcript")
    source_url: Optional[str] = Field(None, description="URL of transcript source")
    earnings_date: Optional[str] = Field(None, description="Date of earnings call YYYY-MM-DD")
    is_demo_data: Optional[bool] = Field(False, description="Flag indicating sample/demo fixture data")


class TranscriptDocument(BaseModel):
    metadata: TranscriptMetadata
    raw_text: str
    file_path: Optional[str] = None


class TranscriptChunk(BaseModel):
    chunk_id: str = Field(..., description="Deterministic chunk ID (e.g. AAPL_Q4_2023_chunk_0)")
    chunk_index: int = Field(..., description="Sequential index within parent transcript")
    text: str = Field(..., description="Cleaned snippet content")
    metadata: Dict[str, Any] = Field(..., description="Attached financial metadata dict")
    speaker: Optional[str] = Field(None, description="Speaker name if detectable")


class IngestionSummary(BaseModel):
    status: str
    transcripts_processed: int
    chunks_created: int
    documents_indexed: int
    collection: str
    errors: List[str] = []


class VectorStoreStatus(BaseModel):
    status: str
    collection_name: str
    total_chunks: int
    persistence_path: str
    is_empty: bool
