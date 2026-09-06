from fastapi import APIRouter, HTTPException
from app.services.ingestion_service import IngestionService
from app.models.transcript import IngestionSummary

router = APIRouter()


@router.post("/ingest", response_model=IngestionSummary)
def trigger_ingestion() -> IngestionSummary:
    """
    Triggers transcript ingestion from backend/data/transcripts/.
    Cleans, chunks, embeds, and stores documents in ChromaDB.
    """
    try:
        service = IngestionService()
        return service.run_ingestion()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.get("/ingest/status")
def get_ingestion_status():
    """Returns basic ingestion pipeline availability."""
    service = IngestionService()
    vs_status = service.vector_store.get_status()
    return {
        "status": "ready",
        "collection": vs_status.collection_name,
        "indexed_chunks": vs_status.total_chunks
    }
