import os
import logging
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from app.models.transcript import TranscriptChunk, VectorStoreStatus
from app.rag.embeddings import get_embedding_function

logger = logging.getLogger(__name__)


class ChromaVectorStore:
    def __init__(self, db_dir: Optional[str] = None, collection_name: Optional[str] = None):
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        self.db_dir = db_dir or os.getenv("CHROMA_DB_DIR", os.path.join(base_dir, "chroma_db"))
        self.collection_name = collection_name or os.getenv("CHROMA_COLLECTION_NAME", "earnings_call_transcripts")
        
        # Ensure persistence directory exists
        os.makedirs(self.db_dir, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=self.db_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        self.embedding_fn = get_embedding_function()
        
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks: List[TranscriptChunk]) -> int:
        """
        Embeds and stores transcript chunks in persistent ChromaDB.
        Uses upsert to prevent duplicate entries on repeated ingestion.
        Returns count of added/updated chunks.
        """
        if not chunks:
            return 0

        ids = [chunk.chunk_id for chunk in chunks]
        texts = [chunk.text for chunk in chunks]
        
        # Convert metadata values to types supported by Chroma (str, int, float, bool)
        metadatas = []
        for chunk in chunks:
            clean_meta = {}
            for k, v in chunk.metadata.items():
                if v is not None:
                    if isinstance(v, (str, int, float, bool)):
                        clean_meta[k] = v
                    else:
                        clean_meta[k] = str(v)
            metadatas.append(clean_meta)

        embeddings = self.embedding_fn.embed_documents(texts)

        # Upsert documents into ChromaDB
        self.collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings
        )

        logger.info(f"Upserted {len(chunks)} chunks into ChromaDB collection '{self.collection_name}'.")
        return len(chunks)

    def get_status(self) -> VectorStoreStatus:
        """Returns diagnostic status of vector database collection."""
        count = self.collection.count()
        return VectorStoreStatus(
            status="connected",
            collection_name=self.collection_name,
            total_chunks=count,
            persistence_path=str(self.db_dir),
            is_empty=(count == 0)
        )

    def clear_collection(self) -> None:
        """Deletes all items in collection."""
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
