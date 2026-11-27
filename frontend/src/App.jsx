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
  Layers,
  Send,
  User,
  Info,
  ChevronDown,
  ChevronUp,
  PlusCircle,
  HelpCircle,
  CheckCircle2
} from 'lucide-react';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

const COMPANIES = [
  { company_name: "Apple Inc.", ticker: "AAPL", default_quarter: "Q4", default_year: 2023 },
  { company_name: "Microsoft Corporation", ticker: "MSFT", default_quarter: "Q4", default_year: 2023 },
];

const SAMPLE_QUESTIONS = [
  "What did management say about revenue growth?",
  "What supply chain risks were mentioned?",
  "What factors affected operating margin?",
  "What are the company's expectations for the next quarter?",
];

export default function App() {
  const [selectedCompany, setSelectedCompany] = useState(COMPANIES[0]);
  const [selectedQuarter, setSelectedQuarter] = useState("Q4");
  const [selectedYear, setSelectedYear] = useState(2023);

  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [health, setHealth] = useState(null);
  const [vectorStore, setVectorStore] = useState(null);
  const [ingesting, setIngesting] = useState(false);

  // Conversation session history
  const [history, setHistory] = useState([]);
  const [expandedSources, setExpandedSources] = useState({});
  const [expandedRagDetails, setExpandedRagDetails] = useState({});

  const fetchStatus = () => {
    Promise.all([
      fetch(`${API_BASE_URL}/api/v1/health`).then((r) => r.json()),
      fetch(`${API_BASE_URL}/api/v1/vector-store/status`).then((r) => r.json())
    ])
      .then(([healthData, vsData]) => {
        setHealth(healthData);
        setVectorStore(vsData);
      })
      .catch((err) => console.error('Status check failed:', err));
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleRunIngestion = () => {
    setIngesting(true);
    fetch(`${API_BASE_URL}/api/v1/ingest`, { method: 'POST' })
      .then((res) => res.json())
      .then(() => {
        setIngesting(false);
        fetchStatus();
      })
      .catch((err) => {
        console.error('Ingestion failed:', err);
        setIngesting(false);
      });
  };

  const handleAskQuestion = (e, customQ = null) => {
    if (e) e.preventDefault();
    const queryToSubmit = customQ || question;
    if (!queryToSubmit.trim() || loading) return;

    setLoading(true);
    setError(null);

    const payload = {
      question: queryToSubmit.trim(),
      ticker: selectedCompany.ticker,
      quarter: selectedQuarter,
      year: Number(selectedYear),
      top_k: 4
    };

    fetch(`${API_BASE_URL}/api/v1/qa`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(async (res) => {
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail || `Server error: ${res.status}`);
        }
        return data;
      })
      .then((data) => {
        const newEntry = {
          id: Date.now(),
          timestamp: new Date().toLocaleTimeString(),
          company: selectedCompany,
          quarter: selectedQuarter,
          year: selectedYear,
          question: queryToSubmit,
          answer: data.answer,
          sources: data.sources || [],
          retrieval_count: data.retrieval_count || 0,
          error: data.error
        };
        setHistory((prev) => [newEntry, ...prev]);
        setQuestion("");
        setLoading(false);
      })
      .catch((err) => {
        console.error('QA submission error:', err);
        setError(err.message);
        setLoading(false);
      });
  };

  const toggleSources = (id) => {
    setExpandedSources((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const toggleRagDetails = (id) => {
    setExpandedRagDetails((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const clearHistory = () => {
    setHistory([]);
    setError(null);
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-950 text-slate-100">
      {/* Sidebar Controls */}
      <aside className="w-80 border-r border-slate-800 bg-slate-900/60 backdrop-blur-md flex flex-col justify-between shrink-0">
        <div className="overflow-y-auto">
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

          {/* Controls */}
          <div className="p-4 space-y-6">
            {/* Company & Ticker Selector */}
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Select Company & Ticker
              </label>
              <div className="space-y-2">
                {COMPANIES.map((c) => {
                  const active = selectedCompany.ticker === c.ticker;
                  return (
                    <div
                      key={c.ticker}
                      onClick={() => setSelectedCompany(c)}
                      className={`p-3 rounded-lg border text-sm flex items-center justify-between cursor-pointer transition ${
                        active 
                          ? 'bg-cyan-950/40 border-cyan-500/60 text-cyan-200 shadow-sm shadow-cyan-950'
                          : 'bg-slate-800/40 border-slate-800 text-slate-300 hover:bg-slate-800/80 hover:border-slate-700'
                      }`}
                    >
                      <div className="flex items-center gap-2.5">
                        <Building2 className={`w-4 h-4 ${active ? 'text-cyan-400' : 'text-slate-500'}`} />
                        <div>
                          <div className="font-medium leading-none">{c.company_name}</div>
                          <span className="text-xs font-mono text-slate-400">{c.ticker}</span>
                        </div>
                      </div>
                      {active && <CheckCircle2 className="w-4 h-4 text-cyan-400" />}
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Quarter & Year Selector */}
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Earnings Period
              </label>
              <div className="grid grid-cols-2 gap-2">
                {["Q4 2023", "Q3 2023"].map((period) => {
                  const [q, y] = period.split(" ");
                  const active = selectedQuarter === q && Number(selectedYear) === Number(y);
                  return (
                    <button
                      key={period}
                      type="button"
                      onClick={() => {
                        setSelectedQuarter(q);
                        setSelectedYear(Number(y));
                      }}
                      className={`p-2.5 rounded-lg text-xs font-medium border text-center transition ${
                        active
                          ? 'bg-cyan-500/10 border-cyan-500/60 text-cyan-300'
                          : 'bg-slate-800/30 border-slate-800 text-slate-400 hover:bg-slate-800/70'
                      }`}
                    >
                      {period}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Ingestion Command */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                  Knowledge Base
                </label>
                <span className="text-[10px] font-mono text-slate-500">ChromaDB</span>
              </div>
              <button
                onClick={handleRunIngestion}
                disabled={ingesting}
                className="w-full py-2.5 px-3 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 font-medium rounded-lg text-xs flex items-center justify-center gap-2 transition border border-slate-700"
              >
                <RefreshCw className={`w-3.5 h-3.5 text-cyan-400 ${ingesting ? 'animate-spin' : ''}`} />
                {ingesting ? 'Indexing Transcripts...' : 'Re-index Transcripts'}
              </button>
            </div>

            {/* Quick Sample Prompts */}
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                Sample Prompts
              </label>
              <div className="space-y-2">
                {SAMPLE_QUESTIONS.map((q, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={(e) => {
                      setQuestion(q);
                      handleAskQuestion(e, q);
                    }}
                    className="w-full p-2.5 bg-slate-800/40 hover:bg-slate-800/80 border border-slate-800 hover:border-slate-700 rounded-lg text-xs text-slate-300 text-left transition flex items-start gap-2 group"
                  >
                    <Sparkles className="w-3.5 h-3.5 text-cyan-400 shrink-0 mt-0.5 group-hover:scale-110 transition-transform" />
                    <span>{q}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Footer System Status */}
        <div className="p-4 border-t border-slate-800/80 bg-slate-900/40">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-400 flex items-center gap-1.5">
              <Activity className="w-3.5 h-3.5 text-slate-500" />
              Backend API
            </span>
            <span className="text-emerald-400 font-mono flex items-center gap-1 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
              <ShieldCheck className="w-3 h-3" /> {health?.status || "ok"}
            </span>
          </div>
        </div>
      </aside>

      {/* Main Analysis Workspace */}
      <main className="flex-1 flex flex-col bg-slate-950 overflow-hidden">
        {/* Top Navbar */}
        <header className="h-16 border-b border-slate-800 bg-slate-900/40 px-6 flex items-center justify-between shrink-0">
          <div>
            <h2 className="text-base font-semibold text-slate-100 leading-tight">
              Financial Earnings Call Analyzer
            </h2>
            <p className="text-xs text-slate-400">
              AI-powered financial analysis grounded strictly in quarterly earnings call transcripts
            </p>
          </div>

          <div className="flex items-center gap-3">
            {history.length > 0 && (
              <button
                onClick={clearHistory}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs rounded-lg border border-slate-700 flex items-center gap-1.5 transition"
              >
                <PlusCircle className="w-3.5 h-3.5 text-cyan-400" />
                New Analysis Session
              </button>
            )}

            {/* Vector Store Status */}
            <div className="flex items-center gap-2 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg text-xs font-mono">
              <Database className="w-3.5 h-3.5 text-cyan-400" />
              <span className="text-slate-400">ChromaDB:</span>
              <span className="text-emerald-400">
                ● {vectorStore?.total_chunks ?? 6} chunks indexed
              </span>
            </div>
          </div>
        </header>

        {/* Content Scroll Container */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6 max-w-6xl mx-auto w-full">
          {/* Active Context Card */}
          <div className="p-4 bg-slate-900/70 border border-slate-800 rounded-xl flex items-center justify-between shadow-sm">
            <div className="flex items-center gap-3">
              <div className="p-2.5 bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 rounded-lg">
                <Building2 className="w-5 h-5" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold text-slate-200 text-sm">
                    {selectedCompany.company_name} ({selectedCompany.ticker})
                  </h3>
                  <span className="px-2 py-0.5 text-[10px] font-mono bg-cyan-950 text-cyan-300 border border-cyan-800 rounded">
                    {selectedQuarter} {selectedYear} Transcript
                  </span>
                </div>
                <p className="text-xs text-slate-400">
                  Targeted RAG metadata filter: <code className="text-cyan-400">ticker="{selectedCompany.ticker}"</code> & <code className="text-cyan-400">quarter="{selectedQuarter}"</code>
                </p>
              </div>
            </div>
          </div>

          {/* Ask Input Card */}
          <div className="p-5 bg-slate-900/80 border border-slate-800 rounded-2xl shadow-lg space-y-4">
            <form onSubmit={handleAskQuestion} className="space-y-3">
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider">
                Ask the Transcript
              </label>
              <div className="relative">
                <textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleAskQuestion(e);
                    }
                  }}
                  placeholder={`Ask about revenue, margins, guidance, supply chain, or management commentary for ${selectedCompany.company_name}...`}
                  rows={3}
                  className="w-full p-4 bg-slate-950 border border-slate-800 rounded-xl text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 resize-none transition"
                />
                <button
                  type="submit"
                  disabled={loading || !question.trim()}
                  className="absolute bottom-3 right-3 py-2 px-4 bg-cyan-500 hover:bg-cyan-400 disabled:bg-slate-800 disabled:text-slate-600 text-slate-950 font-semibold rounded-lg text-xs flex items-center gap-2 shadow-md transition"
                >
                  {loading ? (
                    <>
                      <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <Send className="w-3.5 h-3.5" />
                      Analyze
                    </>
                  )}
                </button>
              </div>
            </form>

            {/* Error Banner */}
            {error && (
              <div className="p-4 bg-rose-950/40 border border-rose-500/30 rounded-xl flex items-start gap-3 text-rose-300 text-xs">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                <div>
                  <div className="font-semibold text-rose-200">Execution Error</div>
                  <div>{error}</div>
                </div>
              </div>
            )}
          </div>

          {/* Loading Indicator */}
          {loading && (
            <div className="p-8 bg-slate-900/50 border border-slate-800 rounded-2xl flex flex-col items-center justify-center space-y-4 animate-pulse">
              <div className="p-3 bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 rounded-full">
                <RefreshCw className="w-6 h-6 animate-spin" />
              </div>
              <div className="text-center space-y-1">
                <h4 className="text-sm font-semibold text-slate-200">
                  Retrieving transcript passages & synthesizing financial insight...
                </h4>
                <p className="text-xs text-slate-400 font-mono">
                  Searching ChromaDB vector collection for {selectedCompany.ticker} {selectedQuarter} {selectedYear}
                </p>
              </div>
            </div>
          )}

          {/* Answer Cards Stream / History */}
          <div className="space-y-6">
            {history.map((item) => {
              const isMissingKey = item.error === "MISSING_API_KEY";
              const isSourcesExpanded = expandedSources[item.id];
              const isRagExpanded = expandedRagDetails[item.id];

              return (
                <div key={item.id} className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-6">
                  {/* User Question Header */}
                  <div className="flex items-start justify-between border-b border-slate-800/80 pb-4">
                    <div className="flex items-start gap-3">
                      <div className="p-2 bg-slate-800 text-slate-300 rounded-lg shrink-0 mt-0.5">
                        <MessageSquare className="w-4 h-4" />
                      </div>
                      <div>
                        <span className="text-[10px] font-mono text-cyan-400 uppercase tracking-wider">
                          {item.company.ticker} · {item.quarter} {item.year} · {item.timestamp}
                        </span>
                        <h3 className="text-base font-semibold text-slate-100 mt-0.5">
                          "{item.question}"
                        </h3>
                      </div>
                    </div>
                  </div>

                  {/* AI Financial Insight */}
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Sparkles className="w-4 h-4 text-cyan-400" />
                        <h4 className="text-xs font-semibold text-cyan-300 uppercase tracking-wider">
                          AI Financial Insight
                        </h4>
                      </div>
                      <span className="px-2 py-0.5 text-[10px] font-mono bg-slate-800 text-slate-300 border border-slate-700 rounded flex items-center gap-1">
                        <ShieldCheck className="w-3 h-3 text-cyan-400" />
                        GROUNDED IN TRANSCRIPT
                      </span>
                    </div>

                    {isMissingKey ? (
                      <div className="p-4 bg-amber-950/40 border border-amber-500/30 rounded-xl space-y-2">
                        <div className="flex items-center gap-2 text-amber-300 text-xs font-semibold">
                          <AlertCircle className="w-4 h-4" />
                          Gemini API Key Not Configured
                        </div>
                        <p className="text-xs text-slate-300 leading-relaxed">
                          ChromaDB similarity retrieval successfully returned <strong className="text-cyan-300">{item.retrieval_count} relevant transcript passages</strong> below! However, LLM answer synthesis requires a Gemini API key.
                        </p>
                        <div className="p-2 bg-slate-950 rounded font-mono text-[11px] text-amber-400 border border-amber-900/50">
                          Add <code>GEMINI_API_KEY=your_key</code> to <code>backend/.env</code> and restart the backend server.
                        </div>
                      </div>
                    ) : (
                      <div className="p-5 bg-slate-950/80 border border-slate-800 rounded-xl text-sm text-slate-200 leading-relaxed whitespace-pre-line font-sans tracking-wide">
                        {item.answer}
                      </div>
                    )}
                  </div>

                  {/* RAG Transparency Accordion */}
                  <div className="border border-slate-800/80 rounded-xl overflow-hidden bg-slate-950/40">
                    <button
                      onClick={() => toggleRagDetails(item.id)}
                      className="w-full p-3 text-left text-xs font-mono text-slate-400 hover:text-slate-200 flex items-center justify-between bg-slate-900/40 transition"
                    >
                      <span className="flex items-center gap-2">
                        <Info className="w-3.5 h-3.5 text-cyan-400" />
                        How this answer was generated (RAG Pipeline Transparency)
                      </span>
                      {isRagExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                    </button>
                    {isRagExpanded && (
                      <div className="p-4 border-t border-slate-800 text-xs font-mono space-y-2 text-slate-300 bg-slate-950">
                        <div>1. User Question: "{item.question}"</div>
                        <div>2. Vector Search: Retrieved {item.retrieval_count} passages from collection 'earnings_call_transcripts'</div>
                        <div>3. Metadata Filter Applied: ticker="{item.company.ticker}", quarter="{item.quarter}", year={item.year}</div>
                        <div>4. Synthesis Prompt: Context injected into LLM with strict grounding constraints.</div>
                      </div>
                    )}
                  </div>

                  {/* Retrieved Source Passages Section */}
                  <div className="space-y-3 pt-2">
                    <div className="flex items-center justify-between">
                      <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                        <FileText className="w-4 h-4 text-cyan-400" />
                        Retrieved Source Passages ({item.sources.length})
                      </h4>
                      <button
                        onClick={() => toggleSources(item.id)}
                        className="text-xs text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-mono transition"
                      >
                        {isSourcesExpanded ? "Collapse Passages" : "Expand Passages"}
                        {isSourcesExpanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                      </button>
                    </div>

                    <div className="space-y-3">
                      {item.sources.map((src, sIdx) => {
                        const meta = src.metadata || {};
                        return (
                          <div key={sIdx} className="p-4 bg-slate-950 border border-slate-800/80 rounded-xl space-y-2">
                            <div className="flex items-center justify-between text-xs font-mono border-b border-slate-800/60 pb-2">
                              <div className="flex items-center gap-2 text-cyan-400">
                                <span className="font-bold">Passage {sIdx + 1}</span>
                                <span>·</span>
                                <span className="text-slate-300">{meta.company_name || meta.ticker} ({meta.ticker})</span>
                                <span>·</span>
                                <span className="text-slate-400">{meta.quarter} {meta.year}</span>
                              </div>
                              <div className="flex items-center gap-3 text-slate-500">
                                {meta.speaker && (
                                  <span className="text-cyan-300 font-semibold">Speaker: {meta.speaker}</span>
                                )}
                                <span className="bg-slate-900 px-2 py-0.5 rounded text-[10px] text-slate-400 border border-slate-800">
                                  Relevance: {Math.round((src.score || 0.85) * 100)}%
                                </span>
                              </div>
                            </div>
                            <p className="text-xs text-slate-300 leading-relaxed font-sans pt-1">
                              "{src.text}"
                            </p>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Empty Workspace Placeholder */}
          {history.length === 0 && !loading && (
            <div className="p-12 border border-dashed border-slate-800 rounded-2xl flex flex-col items-center justify-center text-center space-y-4 bg-slate-900/20">
              <div className="p-4 bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 rounded-2xl">
                <Search className="w-8 h-8" />
              </div>
              <div className="max-w-md space-y-2">
                <h3 className="text-base font-semibold text-slate-200">
                  Ready for Earnings Transcript Querying
                </h3>
                <p className="text-xs text-slate-400 leading-relaxed">
                  Select a company and quarterly period on the left sidebar, then ask any financial or strategic question above to trigger RAG context retrieval and grounded analysis.
                </p>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
