import logging
from typing import List, Dict, Any, Optional
from app.rag.vector_store import ChromaVectorStore
from app.rag.embeddings import get_embedding_function

logger = logging.getLogger(__name__)


class TranscriptRetriever:
    def __init__(self, vector_store: Optional[ChromaVectorStore] = None):
        self.vector_store = vector_store or ChromaVectorStore()
        self.embedding_fn = get_embedding_function()

    def build_where_filter(
        self,
        ticker: Optional[str] = None,
        quarter: Optional[str] = None,
        year: Optional[int] = None,
        transcript_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Constructs ChromaDB metadata filter dictionary."""
        conditions = []
        if ticker:
            conditions.append({"ticker": ticker})
        if quarter:
            conditions.append({"quarter": quarter})
        if year is not None:
            conditions.append({"year": int(year)})
        if transcript_id:
            conditions.append({"transcript_id": transcript_id})

        if not conditions:
            return None
        if len(conditions) == 1:
            return conditions[0]
        return {"$and": conditions}

    def retrieve(
        self,
        query: str,
        ticker: Optional[str] = None,
        quarter: Optional[str] = None,
        year: Optional[int] = None,
        transcript_id: Optional[str] = None,
        top_k: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Retrieves top_k most relevant transcript passages for a given query.
        Applies optional metadata filtering (ticker, quarter, year, transcript_id).
        """
        if not query or not query.strip():
            return []

        collection = self.vector_store.collection
        if collection.count() == 0:
            logger.warning("Vector store is empty. Returning 0 retrieved chunks.")
            return []

        # Generate query embedding vector
        query_embedding = self.embedding_fn.embed_query(query.strip())
        where_clause = self.build_where_filter(ticker, quarter, year, transcript_id)

        # Query ChromaDB collection
        n_results = min(top_k, collection.count())
        query_params = {
            "query_embeddings": [query_embedding],
            "n_results": n_results,
            "include": ["documents", "metadatas", "distances"]
        }
        if where_clause:
            query_params["where"] = where_clause

        try:
            results = collection.query(**query_params)
        except Exception as e:
            logger.error(f"ChromaDB query error with filter {where_clause}: {e}")
            # Fallback without filter if filter query encounters schema mismatch
            if where_clause:
                query_params.pop("where", None)
                results = collection.query(**query_params)
            else:
                return []

        retrieved_chunks = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metadatas = results["metadatas"][0] if "metadatas" in results and results["metadatas"] else [{}] * len(docs)
            ids = results["ids"][0] if "ids" in results and results["ids"] else [f"doc_{i}" for i in range(len(docs))]
            distances = results["distances"][0] if "distances" in results and results["distances"] else [0.0] * len(docs)

            for doc, meta, doc_id, dist in zip(docs, metadatas, ids, distances):
                # Calculate similarity score (for cosine distance, similarity = 1 - distance)
                similarity_score = max(0.0, min(1.0, 1.0 - dist))
                retrieved_chunks.append({
                    "document_id": doc_id,
                    "text": doc,
                    "metadata": meta,
                    "score": round(similarity_score, 4)
                })

        logger.info(f"Retrieved {len(retrieved_chunks)} relevant chunks for query: '{query[:40]}...' (filter: {where_clause})")
        return retrieved_chunks
