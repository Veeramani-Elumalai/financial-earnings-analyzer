# Financial Earnings Call Analyzer 📈🤖

An enterprise-grade, production-quality RAG (Retrieval-Augmented Generation) application designed for financial analysts and investors. It enables querying quarterly earnings-call transcripts using natural language, retrieving grounded passages, and synthesizing precise financial insights with citations.

---

## 🏛️ Core Architecture

```
[ Transcript Data Source ] (.md / .txt / .json in backend/data/transcripts/)
         │
         ▼
[ Transcript Loader ] ──> (Parses YAML frontmatter & validates metadata schema)
         │
         ▼
[ Text Cleaning Utility ] ──> (Preserves speakers, Q&A blocks, $, %, and financial metrics)
         │
         ▼
[ Semantic Text Chunker ] ──> (Recursive splitting: 1200 char size / 200 overlap + metadata tagging)
         │
         ▼
[ Embeddings Abstraction ] ──> (OpenAI Embeddings with local deterministic fallback)
         │
         ▼
[ Persistent ChromaDB ] ──> (backend/chroma_db/ with upsert deduplication by chunk_id)
         │
         ▼
[ Similarity Retrieval ] ──> (Top-k context passages filtered by metadata - Phase 3)
         │
         ▼
[ LLM Synthesis ] ──> (Grounded answers restricted strictly to context - Phase 3)
         │
         ▼
[ React + Vite UI ] ──> (Financial research dashboard with live vector-store status)
```

---

## 📄 Transcript Metadata Schema & Format

Transcripts are stored under `backend/data/transcripts/` in `.md`, `.txt`, or `.json` format. Markdown transcripts utilize YAML frontmatter:

```markdown
---
company_name: "Apple Inc."
ticker: "AAPL"
quarter: "Q4"
year: 2023
transcript_id: "AAPL_Q4_2023"
source: "public_transcript"
source_url: "https://www.apple.com/investor/earnings-call-q4-2023"
earnings_date: "2023-11-02"
is_demo_data: true
---

# Apple Inc. Q4 2023 Earnings Call Transcript
...
```

### Required Metadata Fields
- `company_name`: Legal name of corporation
- `ticker`: Stock ticker symbol
- `quarter`: Quarter identifier (`Q1`, `Q2`, `Q3`, `Q4`)
- `year`: Fiscal year (e.g. `2023`)
- `transcript_id`: Unique identifier (e.g. `AAPL_Q4_2023`)

---

## ⚡ How Ingestion Works

1. **Discovery & Validation**: `TranscriptLoaderService` reads transcript files and validates metadata against the `TranscriptMetadata` Pydantic model.
2. **Text Formatting**: `clean_transcript_text()` strips extraneous artifacts while strictly preserving speaker attributions (`Tim Cook:`), Q&A sections, percentages (`16%`), dollar figures (`$89.5 billion`), and currency indicators.
3. **Recursive Chunking**: `TranscriptChunker` generates ~1200 character chunks with 200 character overlap. Each chunk receives a stable `chunk_id` (`{ticker}_{quarter}_{year}_chunk_{index}`) and retains all metadata.
4. **Vector Indexing**: `ChromaVectorStore` generates vector embeddings via OpenAI (or local fallback) and upserts chunks into persistent ChromaDB storage in `backend/chroma_db/`.
5. **Deduplication**: Re-running ingestion updates existing chunk IDs without creating duplicate records.

---

## 🚀 Running Ingestion

### Option A: Command Line Interface (CLI)

Place your transcript file in `backend/data/transcripts/` and execute:

```bash
cd backend

# Windows PowerShell:
.\venv\Scripts\python.exe -m app.services.ingestion_service

# Linux/macOS:
python3 -m app.services.ingestion_service
```

### Option B: API Endpoint

Trigger ingestion programmatically or from the frontend interface:

```bash
curl -X POST http://localhost:8000/api/v1/ingest
```

Response format:
```json
{
  "status": "success",
  "transcripts_processed": 2,
  "chunks_created": 6,
  "documents_indexed": 6,
  "collection": "earnings_call_transcripts",
  "errors": []
}
```

---

## 📡 API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/health` | `GET` | Returns backend operational status & version |
| `/api/v1/vector-store/status` | `GET` | Returns collection chunk count, status, and DB path |
| `/api/v1/ingest` | `POST` | Triggers raw transcript processing & ChromaDB indexing |
| `/api/v1/ingest/status` | `GET` | Returns vector store index status for ingestion UI |

---

## 🧪 Running Unit Tests

```bash
cd backend
.\venv\Scripts\python.exe -m pytest tests/ -v
```

Test coverage includes:
- Text cleaner formatting & financial token preservation
- Frontmatter & metadata validation
- Semantic chunking & chunk ID generation
- ChromaDB persistence & duplicate chunk deduplication

---

## 🔑 Environment Variables (`backend/.env`)

```env
# Application Configuration
PORT=8000
ENVIRONMENT=development

# AI & LLM Settings
OPENAI_API_KEY=your_openai_api_key_here
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

# Vector Database Configuration
CHROMA_DB_DIR=./chroma_db
CHROMA_COLLECTION_NAME=earnings_call_transcripts
```
