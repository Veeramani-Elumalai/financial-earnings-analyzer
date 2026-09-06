# Financial Earnings Call Analyzer 📈🤖

An enterprise-grade, production-quality RAG (Retrieval-Augmented Generation) application designed for financial analysts and investors. It enables querying quarterly earnings-call transcripts using natural language, retrieving grounded passages, and synthesizing precise financial insights with exact source citations.

---

## 🎯 What It Does

- **Natural Language Transcript Queries**: Ask questions about revenue, gross margins, supply chain bottlenecks, management guidance, or forward risks.
- **Genuine RAG Pipeline**: Uses ChromaDB vector similarity search to find the most relevant transcript passages and synthesizes an answer grounded strictly in those passages.
- **Source Citation & Grounding**: Displays exact retrieved transcript snippets, speaker names, financial metrics, and similarity relevance scores alongside the answer.
- **RAG Transparency**: Provides an expandable breakdown showing the exact query, chunk count, and metadata filters applied.
- **Financial Research Dashboard**: Modern UI with company/ticker selection (Apple AAPL, Microsoft MSFT), period selectors, sample prompt cards, and live system status indicators.

---

## 🏛️ RAG Architecture

```
USER QUESTION (e.g., "What supply chain risks were mentioned?")
         │
         ▼
[ Query Embedding ] ──> (OpenAI / Local Deterministic Embedding)
         │
         ▼
[ ChromaDB Vector Search ] ──> (Filtered by metadata: ticker="AAPL", quarter="Q4", year=2023)
         │
         ▼
[ Top Relevant Passages ] ──> (Retrieved top_k=4 chunks with text, speaker & scores)
         │
         ▼
[ LLM Grounded Prompt ] ──> (Strict financial system prompt: answer ONLY from context)
         │
         ▼
[ Grounded Financial Insight ] + [ Source Citation Passages ]
```

---

## 🛠️ Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Lucide Icons, Recharts
- **Backend**: Python 3.10+, FastAPI, Uvicorn, Pydantic v2
- **AI / RAG**: LangChain, ChromaDB, OpenAI Embeddings / Chat (fallback ready)

---

## ⚙️ Quick Start & Local Setup

### Prerequisites
- Python 3.10+
- Node.js 18+ and `npm`

### 1. Backend Setup

```bash
cd backend

# Create & activate virtual environment:
python -m venv venv

# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# Linux/macOS:
source venv/bin/activate

# Install dependencies:
pip install -r requirements.txt

# Create environment file:
cp .env.example .env

# Run ingestion (populates ChromaDB with demo transcripts):
python -m app.services.ingestion_service

# Start FastAPI server:
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend

# Install packages:
npm install

# Start Vite dev server:
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 🔑 Environment Variables (`backend/.env`)

```env
# Application Configuration
PORT=8000
ENVIRONMENT=development

# AI & LLM Settings
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

# Vector Database Configuration
CHROMA_DB_DIR=./chroma_db
CHROMA_COLLECTION_NAME=earnings_call_transcripts
```

*Note: If `OPENAI_API_KEY` is omitted, the vector search pipeline and UI continue working cleanly with local embeddings and source passage retrieval.*

---

## 📡 API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/health` | `GET` | API health and system timestamp |
| `/api/v1/vector-store/status` | `GET` | Collection chunk count and persistence status |
| `/api/v1/ingest` | `POST` | Processes transcripts in `data/transcripts/` into ChromaDB |
| `/api/v1/search` | `POST` | Similarity retrieval endpoint (without LLM synthesis) |
| `/api/v1/qa` | `POST` | Complete RAG pipeline: returns grounded answer + source citations |

---

## 🧪 Testing

Run unit & integration test suite:

```bash
cd backend
.\venv\Scripts\python.exe -m pytest tests/ -v
```

---

## ⚠️ Disclaimer & Limitations

- The transcripts provided in `backend/data/transcripts/` are sample demo fixtures for pipeline evaluation.
- RAG synthesis is restricted to retrieved transcript content and does not constitute formal financial or investment advice.
