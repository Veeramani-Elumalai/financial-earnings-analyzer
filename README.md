# Financial Earnings Call Analyzer 📈🤖

An enterprise-grade, production-quality RAG (Retrieval-Augmented Generation) application designed for financial analysts and investors. It enables querying quarterly earnings-call transcripts using natural language, retrieving grounded passages, and synthesizing precise financial insights with citations.

---

## 🏛️ Core Architecture

```
[ Transcript Data Source ]
         │
         ▼
[ Ingestion & Provider Layer ] ──> (Pluggable interface for local transcripts or APIs)
         │
         ▼
[ Text Cleaning & Semantic Chunking ]
         │
         ▼
[ Metadata Attachment ] ──> (company, ticker, quarter, year, speaker, source)
         │
         ▼
[ Vector Embeddings ] ──> (OpenAI / HuggingFace Embeddings)
         │
         ▼
[ ChromaDB Vector Store ]
         │
         ▼
[ Similarity Retrieval ] ──> (Top-k context passages filtered by metadata)
         │
         ▼
[ LLM Synthesis ] ──> (Grounded answers restricted strictly to context)
         │
         ▼
[ React + Vite UI ] ──> (Financial research dashboard with passage citations)
```

---

## 🚀 Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, Lucide Icons
- **Backend**: Python 3.10+, FastAPI, Uvicorn, Pydantic v2
- **AI / RAG**: LangChain, ChromaDB, Vector Embeddings, LLM Provider (configurable via `.env`)

---

## 📁 Repository Structure

```
financial-earnings-analyzer/
├── frontend/                 # React + Vite + Tailwind CSS dashboard
│   ├── src/                  # React components, UI layout, state
│   ├── public/               # Static assets
│   ├── package.json          # Frontend dependencies & scripts
│   ├── vite.config.js        # Vite configuration & proxy settings
│   └── .env.example          # Frontend environment variables template
├── backend/                  # FastAPI backend server
│   ├── app/
│   │   ├── main.py           # FastAPI entrypoint
│   │   ├── api/              # Route handlers (health, transcripts, rag)
│   │   ├── services/         # Pluggable transcript provider services
│   │   ├── rag/              # Chunking, embedding, vector store & RAG pipeline
│   │   ├── models/           # Pydantic schemas & data models
│   │   └── utils/            # Helper utilities
│   ├── data/                 # Raw transcript data store
│   │   ├── transcripts/      # Raw transcript files (JSON / TXT)
│   │   └── processed/        # Extracted chunk metadata
│   ├── chroma_db/            # Chroma vector database storage directory
│   ├── requirements.txt      # Python dependencies
│   └── .env.example          # Backend environment variables template
├── README.md                 # Project architecture & setup documentation
└── .gitignore                # Git ignore configuration
```

---

## ⚙️ Quick Start & Local Setup

### Prerequisites
- Python 3.10 or higher
- Node.js 18+ and `npm`

### 1. Backend Setup

```bash
cd backend
python -m venv venv

# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# On Linux/macOS:
source venv/bin/activate

# Install dependencies:
pip install -r requirements.txt

# Copy environment variables:
cp .env.example .env

# Run FastAPI server:
uvicorn app.main:app --reload --port 8000
```

Verify backend health at: `http://localhost:8000/api/v1/health`

### 2. Frontend Setup

```bash
cd frontend
npm install

# Copy environment variables:
cp .env.example .env

# Start dev server:
npm run dev
```

Open application at: `http://localhost:5173`

---

## 🎯 Important Design Constraints & Guarantees

1. **Genuine RAG**: Answers are synthesized dynamically strictly from retrieved transcript passages stored in ChromaDB. No hardcoded or generic answers.
2. **Provider Abstraction**: Ingestion is decoupled behind a provider interface, allowing future transitions from local sample transcripts to SEC EDGAR / commercial earnings call API providers without touching the RAG pipeline.
3. **Citations & Grounding**: Every answer displays the exact transcript passage snippets and metadata (company, ticker, quarter, year, speaker).
