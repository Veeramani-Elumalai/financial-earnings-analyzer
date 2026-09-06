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
  Sparkles
} from 'lucide-react';

export default function App() {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch('/api/v1/health')
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setHealth(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error('Health check failed:', err);
        setError(err.message);
        setLoading(false);
      });
  }, []);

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
            <h2 className="text-base font-semibold text-slate-200">Financial Earnings Call Analyzer Shell</h2>
            <span className="px-2 py-0.5 text-xs font-mono bg-cyan-950 text-cyan-400 border border-cyan-800 rounded">
              v0.1.0 MVP
            </span>
          </div>
          <div className="flex items-center gap-4 text-xs font-mono text-slate-400">
            <div className="flex items-center gap-1.5">
              <Database className="w-3.5 h-3.5 text-slate-500" />
              ChromaDB Index: Ready
            </div>
          </div>
        </header>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-8 space-y-6">
          {/* Welcome Scaffolding Banner */}
          <div className="p-6 bg-gradient-to-br from-slate-900 via-slate-900/80 to-cyan-950/30 border border-cyan-500/20 rounded-2xl shadow-xl">
            <div className="flex items-start gap-4">
              <div className="p-3 bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 rounded-xl shrink-0">
                <MessageSquare className="w-6 h-6" />
              </div>
              <div className="space-y-2">
                <h3 className="text-lg font-semibold text-slate-100">
                  Phase 1 Initialization Complete
                </h3>
                <p className="text-sm text-slate-300 leading-relaxed max-w-3xl">
                  The frontend dashboard shell and backend FastAPI server are initialized. Ready for Phase 2: Ingestion pipeline, semantic chunking with metadata, ChromaDB vector indexing, and grounded RAG answer synthesis.
                </p>
              </div>
            </div>
          </div>

          {/* Health Status Diagnostic Card */}
          <div className="p-5 bg-slate-900/50 border border-slate-800 rounded-xl space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                <Terminal className="w-4 h-4 text-cyan-400" />
                Backend Connection Status
              </h4>
              <span className="text-xs font-mono text-slate-500">GET /api/v1/health</span>
            </div>

            <div className="bg-slate-950 p-4 rounded-lg font-mono text-xs text-slate-300 border border-slate-800/80 overflow-x-auto">
              {loading ? (
                <div className="text-slate-500">Pinging backend health endpoint...</div>
              ) : error ? (
                <div className="text-rose-400">Error connecting to API backend: {error}</div>
              ) : (
                <pre>{JSON.stringify(health, null, 2)}</pre>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
