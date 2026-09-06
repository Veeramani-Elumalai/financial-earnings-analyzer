import logging
import sys
from typing import Optional
from app.services.transcript_loader import TranscriptLoaderService
from app.rag.chunker import TranscriptChunker
from app.rag.vector_store import ChromaVectorStore
from app.models.transcript import IngestionSummary

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(
        self,
        loader: Optional[TranscriptLoaderService] = None,
        chunker: Optional[TranscriptChunker] = None,
        vector_store: Optional[ChromaVectorStore] = None
    ):
        self.loader = loader or TranscriptLoaderService()
        self.chunker = chunker or TranscriptChunker()
        self.vector_store = vector_store or ChromaVectorStore()

    def run_ingestion(self) -> IngestionSummary:
        errors = []
        total_chunks = 0
        documents_processed = 0

        try:
            logger.info("Starting transcript ingestion pipeline...")
            documents = self.loader.load_all_transcripts()
            
            if not documents:
                logger.warning("No valid transcript files discovered for ingestion.")
                return IngestionSummary(
                    status="completed_no_files",
                    transcripts_processed=0,
                    chunks_created=0,
                    documents_indexed=0,
                    collection=self.vector_store.collection_name,
                    errors=["No valid transcript documents found in data/transcripts/"]
                )

            all_chunks = []
            for doc in documents:
                try:
                    chunks = self.chunker.split_document(doc)
                    all_chunks.extend(chunks)
                    documents_processed += 1
                    logger.info(f"Processed '{doc.metadata.company_name}' ({doc.metadata.transcript_id}): generated {len(chunks)} chunks.")
                except Exception as ex:
                    err_msg = f"Failed to chunk document {doc.metadata.transcript_id}: {str(ex)}"
                    logger.error(err_msg)
                    errors.append(err_msg)

            if all_chunks:
                indexed_count = self.vector_store.add_chunks(all_chunks)
                total_chunks = len(all_chunks)
            else:
                indexed_count = 0

            status_str = "success" if not errors else "partial_success"

            summary = IngestionSummary(
                status=status_str,
                transcripts_processed=documents_processed,
                chunks_created=total_chunks,
                documents_indexed=total_chunks,
                collection=self.vector_store.collection_name,
                errors=errors
            )

            logger.info(f"Ingestion completed. Processed {documents_processed} transcripts into {total_chunks} chunks.")
            return summary

        except Exception as e:
            err = f"Ingestion pipeline failed: {str(e)}"
            logger.error(err)
            return IngestionSummary(
                status="failed",
                transcripts_processed=documents_processed,
                chunks_created=0,
                documents_indexed=0,
                collection=self.vector_store.collection_name,
                errors=[err]
            )


def main():
    service = IngestionService()
    summary = service.run_ingestion()
    print("\n================ INGESTION SUMMARY ================")
    print(f"Status:                {summary.status}")
    print(f"Transcripts Processed: {summary.transcripts_processed}")
    print(f"Chunks Created:        {summary.chunks_created}")
    print(f"Documents Indexed:     {summary.documents_indexed}")
    print(f"Collection:            {summary.collection}")
    if summary.errors:
        print(f"Errors:                {summary.errors}")
    print("===================================================\n")


if __name__ == "__main__":
    main()
