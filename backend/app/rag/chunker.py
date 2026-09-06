import re
from typing import List, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.models.transcript import TranscriptDocument, TranscriptChunk


class TranscriptChunker:
    def __init__(self, chunk_size: int = 1200, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            keep_separator=True
        )

    def extract_primary_speaker(self, text: str) -> Optional[str]:
        """Detects speaker format such as 'Tim Cook:' or 'Luca Maestri:' at line start."""
        match = re.search(r'^\*\*([^*]+)\*\*:|^([A-Z][a-z]+ [A-Z][a-z]+):', text, re.MULTILINE)
        if match:
            return (match.group(1) or match.group(2)).strip()
        return None

    def split_document(self, document: TranscriptDocument) -> List[TranscriptChunk]:
        """Splits a TranscriptDocument into TranscriptChunk objects with metadata attached."""
        raw_chunks = self.text_splitter.split_text(document.raw_text)
        meta_dict = document.metadata.model_dump()
        
        chunks = []
        for idx, chunk_text in enumerate(raw_chunks):
            chunk_id = f"{document.metadata.ticker}_{document.metadata.quarter}_{document.metadata.year}_chunk_{idx}"
            speaker = self.extract_primary_speaker(chunk_text)
            
            chunk_meta = {
                **meta_dict,
                "chunk_index": idx,
                "chunk_id": chunk_id,
            }
            if speaker:
                chunk_meta["speaker"] = speaker

            chunks.append(
                TranscriptChunk(
                    chunk_id=chunk_id,
                    chunk_index=idx,
                    text=chunk_text,
                    metadata=chunk_meta,
                    speaker=speaker
                )
            )

        return chunks
