from fastapi import APIRouter
from app.rag.vector_store import ChromaVectorStore
from app.models.transcript import VectorStoreStatus

router = APIRouter()


@router.get("/vector-store/status", response_model=VectorStoreStatus)
def get_vector_store_status() -> VectorStoreStatus:
    """
    Returns current persistent ChromaDB status, collection name, and indexed chunk count.
    """
    store = ChromaVectorStore()
    return store.get_status()
