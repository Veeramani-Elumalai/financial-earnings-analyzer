import os
import shutil
import tempfile
import pytest
from pathlib import Path

from app.utils.text_cleaner import clean_transcript_text
from app.models.transcript import TranscriptMetadata, TranscriptDocument
from app.services.transcript_loader import TranscriptLoaderService, parse_frontmatter
from app.rag.chunker import TranscriptChunker
from app.rag.vector_store import ChromaVectorStore


def test_text_cleaner():
    raw_text = """---
header: info
---

Good morning, everyone!

Revenue grew by 16% year-over-year to $22.3 billion in Q4 2023.

---

Tim Cook: We are confident in our inventory position.
"""
    cleaned = clean_transcript_text(raw_text)
    assert "$22.3 billion" in cleaned
    assert "16%" in cleaned
    assert "Tim Cook:" in cleaned
    assert "---" not in cleaned


def test_parse_frontmatter():
    content = """---
company_name: "Test Corp"
ticker: "TST"
quarter: "Q1"
year: 2024
transcript_id: "TST_Q1_2024"
---
Body text here.
"""
    meta, body = parse_frontmatter(content)
    assert meta["ticker"] == "TST"
    assert meta["year"] == 2024
    assert body.strip() == "Body text here."


def test_transcript_chunker_and_metadata():
    doc_meta = TranscriptMetadata(
        company_name="Test Corp",
        ticker="TST",
        quarter="Q1",
        year=2024,
        transcript_id="TST_Q1_2024",
        source="unit_test"
    )
    long_text = ("This is sentence number one. " * 30) + "\n\nTim Cook: Revenue exceeded expectations."
    doc = TranscriptDocument(metadata=doc_meta, raw_text=long_text)
    
    chunker = TranscriptChunker(chunk_size=200, chunk_overlap=30)
    chunks = chunker.split_document(doc)
    
    assert len(chunks) > 0
    first_chunk = chunks[0]
    assert first_chunk.metadata["ticker"] == "TST"
    assert first_chunk.metadata["transcript_id"] == "TST_Q1_2024"
    assert first_chunk.chunk_id == "TST_Q1_2024_chunk_0"


def test_chroma_vector_store_and_deduplication():
    temp_dir = tempfile.mkdtemp()
    try:
        store = ChromaVectorStore(db_dir=temp_dir, collection_name="test_collection")
        
        doc_meta = TranscriptMetadata(
            company_name="Test Corp",
            ticker="TST",
            quarter="Q1",
            year=2024,
            transcript_id="TST_Q1_2024"
        )
        doc = TranscriptDocument(metadata=doc_meta, raw_text="First test paragraph for vector index. Tim Cook: Growth was 15%.")
        chunker = TranscriptChunker(chunk_size=500, chunk_overlap=50)
        chunks = chunker.split_document(doc)
        
        # First ingestion
        count1 = store.add_chunks(chunks)
        assert count1 == len(chunks)
        assert store.get_status().total_chunks == len(chunks)
        
        # Re-run ingestion with exact same chunks (duplicate check)
        count2 = store.add_chunks(chunks)
        assert count2 == len(chunks)
        # Total count should remain identical because IDs match
        assert store.get_status().total_chunks == len(chunks)
        
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
