import React, { useState, useEffect } from 'react';
import { 
  Building2, 
  Search, 
  FileText, 
  TrendingUp, 
  ShieldCheck, 
  AlertCircle, 
  Database,
  Terminal,
  Activity,
  ChevronRight,
  MessageSquare,
  Sparkles,
  RefreshCw,
  Layers
} from 'lucide-react';

export default function App() {
  const [health, setHealth] = useState(null);
  const [vectorStore, setVectorStore] = useState(null);
  const [loading, setLoading] = useState(true);
  const [ingesting, setIngesting] = useState(false);
  const [error, setError] = useState(null);

  const fetchStatus = () => {
    setLoading(true);
    Promise.all([
      fetch('/api/v1/health').then((r) => r.json()),
      fetch('/api/v1/vector-store/status').then((r) => r.json())
    ])
      .then(([healthData, vsData]) => {
        setHealth(healthData);
        setVectorStore(vsData);
        setLoading(false);
      })
      .catch((err) => {
        console.error('Status fetch failed:', err);
        setError(err.message);
        setLoading(false);
      });
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleRunIngestion = () => {
    setIngesting(true);
    fetch('/api/v1/ingest', { method: 'POST' })
      .then((res) => res.json())
      .then((data) => {
        setIngesting(false);
        fetchStatus();
      })
      .catch((err) => {
        console.error('Ingestion failed:', err);
        setIngesting(false);
      });
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-950 text-slate-100">
      {/* Sidebar / Filter Controls */}
      <aside className="w-80 border-r border-slate-800 bg-slate-900/60 backdrop-blur-md flex flex-col justify-between">
        <div>
          {/* Header Branding */}
          <div className="p-5 border-b border-slate-800 flex items-center gap-3">
            <div className="p-2.5 bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 rounded-xl shadow-lg shadow-cyan-950/40">
              <TrendingUp className="w-6 h-6" />
            </div>
            <div>
              <h1 className="font-bold text-slate-100 text-base tracking-tight leading-tight">
                Earnings Intelligence
              </h1>
              <p className="text-xs text-slate-400 font-mono">RAG Transcript Analyzer</p>
            </div>
          </div>

          {/* Navigation & Selector Preview */}
          <div className="p-4 space-y-6">
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Company & Ticker
              </label>
              <div className="p-3 bg-slate-800/60 border border-slate-700/60 rounded-lg flex items-center justify-between text-sm cursor-pointer hover:border-slate-600 transition">
                <div className="flex items-center gap-2">
                  <Building2 className="w-4 h-4 text-cyan-400" />
                  <span className="font-medium text-slate-200">Apple Inc. (AAPL)</span>
                </div>
                <ChevronRight className="w-4 h-4 text-slate-500" />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Earnings Period
              </label>
              <div className="grid grid-cols-2 gap-2">
                <div className="p-2.5 bg-slate-800/60 border border-cyan-500/50 text-cyan-300 rounded-lg text-xs font-medium text-center">
                  Q4 2023
                </div>
                <div className="p-2.5 bg-slate-800/30 border border-slate-800 text-slate-400 rounded-lg text-xs font-medium text-center">
                  Q3 2023
                </div>
              </div>
            </div>

            {/* Ingestion Trigger Button */}
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Knowledge Base Ingestion
              </label>
              <button
                onClick={handleRunIngestion}
                disabled={ingesting}
                className="w-full py-2.5 px-3 bg-cyan-600 hover:bg-cyan-500 disabled:bg-slate-800 text-slate-950 font-semibold rounded-lg text-xs flex items-center justify-center gap-2 transition shadow-md shadow-cyan-950/40"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${ingesting ? 'animate-spin' : ''}`} />
                {ingesting ? 'Indexing Transcripts...' : 'Ingest Transcripts'}
              </button>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Sample Questions
              </label>
              <div className="space-y-2">
                {[
                  "What did management say about revenue growth?",
                  "What supply chain risks were mentioned?",
                  "What are the margin expectations for next quarter?"
                ].map((q, idx) => (
                  <div key={idx} className="p-2.5 bg-slate-800/40 hover:bg-slate-800/80 border border-slate-800 hover:border-slate-700 rounded-lg text-xs text-slate-300 cursor-pointer transition flex items-start gap-2">
                    <Sparkles className="w-3.5 h-3.5 text-cyan-400 shrink-0 mt-0.5" />
                    <span>{q}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* System Health Status Footer */}
        <div className="p-4 border-t border-slate-800/80 bg-slate-900/40">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-400 flex items-center gap-1.5">
              <Activity className="w-3.5 h-3.5 text-slate-500" />
              API Health
            </span>
            {loading ? (
              <span className="text-amber-400 font-mono animate-pulse">Connecting...</span>
            ) : error ? (
              <span className="text-rose-400 font-mono flex items-center gap-1">
                <AlertCircle className="w-3 h-3" /> Error
              </span>
            ) : (
              <span className="text-emerald-400 font-mono flex items-center gap-1 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                <ShieldCheck className="w-3 h-3" /> {health?.status}
              </span>
            )}
          </div>
        </div>
      </aside>

      {/* Main Analysis Workspace */}
      <main className="flex-1 flex flex-col bg-slate-950 overflow-hidden">
        {/* Top Navbar */}
        <header className="h-16 border-b border-slate-800 bg-slate-900/40 px-6 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h2 className="text-base font-semibold text-slate-200">Financial Earnings Call Analyzer</h2>
            <span className="px-2 py-0.5 text-xs font-mono bg-cyan-950 text-cyan-400 border border-cyan-800 rounded">
              v0.2.0 Phase 2
            </span>
          </div>

          {/* Real ChromaDB Vector Store Status Indicator */}
          <div className="flex items-center gap-4 text-xs font-mono">
            <div className="flex items-center gap-2 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg">
              <Database className="w-3.5 h-3.5 text-cyan-400" />
              <span className="text-slate-300">ChromaDB:</span>
              {vectorStore?.is_empty ? (
                <span className="text-amber-400 flex items-center gap-1">
                  ● Empty (0 chunks)
                </span>
              ) : (
                <span className="text-emerald-400 flex items-center gap-1">
                  ● {vectorStore?.total_chunks ?? 0} chunks indexed
                </span>
              )}
            </div>
          </div>
        </header>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-8 space-y-6">
          {/* Phase 2 Banner */}
          <div className="p-6 bg-gradient-to-br from-slate-900 via-slate-900/80 to-cyan-950/30 border border-cyan-500/20 rounded-2xl shadow-xl">
            <div className="flex items-start gap-4">
              <div className="p-3 bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 rounded-xl shrink-0">
                <Layers className="w-6 h-6" />
              </div>
              <div className="space-y-2">
                <h3 className="text-lg font-semibold text-slate-100">
                  Phase 2 RAG Ingestion Engine Ready
                </h3>
                <p className="text-sm text-slate-300 leading-relaxed max-w-3xl">
                  Transcripts are cleaned, metadata-tagged, recursively split, and stored in persistent ChromaDB. Ready for Phase 3 similarity retrieval, context injection, and grounded LLM answer synthesis.
                </p>
              </div>
            </div>
          </div>

          {/* Diagnostics Grid */}
          <div className="grid grid-cols-2 gap-6">
            {/* Vector Database Card */}
            <div className="p-5 bg-slate-900/50 border border-slate-800 rounded-xl space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                  <Database className="w-4 h-4 text-cyan-400" />
                  Vector Store Status
                </h4>
                <span className="text-xs font-mono text-slate-500">GET /api/v1/vector-store/status</span>
              </div>
              <div className="bg-slate-950 p-4 rounded-lg font-mono text-xs text-slate-300 border border-slate-800/80 overflow-x-auto">
                <pre>{JSON.stringify(vectorStore, null, 2)}</pre>
              </div>
            </div>

            {/* Health Endpoint Card */}
            <div className="p-5 bg-slate-900/50 border border-slate-800 rounded-xl space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                  <Terminal className="w-4 h-4 text-cyan-400" />
                  API Health Status
                </h4>
                <span className="text-xs font-mono text-slate-500">GET /api/v1/health</span>
              </div>
              <div className="bg-slate-950 p-4 rounded-lg font-mono text-xs text-slate-300 border border-slate-800/80 overflow-x-auto">
                <pre>{JSON.stringify(health, null, 2)}</pre>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
