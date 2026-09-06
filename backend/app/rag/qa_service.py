import logging
from typing import List, Dict, Any, Optional
from app.rag.retriever import TranscriptRetriever
from app.rag.llm import LLMService

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a senior financial analyst assistant specializing in earnings call analysis.
Your job is to answer user questions regarding corporate quarterly earnings calls strictly based on the retrieved transcript context provided below.

STRICT GROUNDING RULES:
1. Answer ONLY using information explicitly stated in the retrieved transcript context below.
2. Do NOT invent facts, assume unstated metrics, or draw outside knowledge.
3. If the context does not contain sufficient details to answer the question, state explicitly:
   "The available transcript does not provide enough information to answer this question."
4. Preserve exact financial numbers, percentages (e.g. 16%), currencies (e.g. $89.5 billion), and dates.
5. Clearly distinguish management statements (CEO, CFO) from analyst questions.
6. Do NOT provide personalized investment advice or buy/sell stock recommendations.
7. Format the response clearly using Markdown formatting with sections where appropriate (e.g. **Summary**, **Key Points**, **Financial Implications**, **Risks / Outlook**).

--- RETRIEVED TRANSCRIPT CONTEXT ---
{context}
--- END RETRIEVED CONTEXT ---

USER QUESTION:
{question}

FINANCIAL ANALYSIS GROUNDED ANSWER:
"""


class QAService:
    def __init__(self, retriever: Optional[TranscriptRetriever] = None, llm_service: Optional[LLMService] = None):
        self.retriever = retriever or TranscriptRetriever()
        self.llm_service = llm_service or LLMService()

    def answer_question(
        self,
        question: str,
        ticker: Optional[str] = None,
        quarter: Optional[str] = None,
        year: Optional[int] = None,
        top_k: int = 4
    ) -> Dict[str, Any]:
        """
        Executes complete RAG pipeline:
        1. Retrieve top_k relevant transcript chunks with metadata filtering.
        2. Format retrieved context block.
        3. Invoke LLM with strict grounding prompt.
        4. Return structured grounded answer + sources.
        """
        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # 1. Retrieve chunks
        sources = self.retriever.retrieve(
            query=question.strip(),
            ticker=ticker,
            quarter=quarter,
            year=year,
            top_k=top_k
        )

        # 2. Check if vector store returned zero chunks
        if not sources:
            return {
                "question": question,
                "answer": "The available transcript does not provide enough information to answer this question.",
                "sources": [],
                "retrieval_count": 0
            }

        # 3. Check if LLM is configured
        if not self.llm_service.is_configured():
            # Return custom configuration notice without failing vector search
            return {
                "question": question,
                "answer": "AI analysis is not configured. Add OPENAI_API_KEY to backend/.env and restart the backend.",
                "sources": sources,
                "retrieval_count": len(sources),
                "error": "MISSING_API_KEY"
            }

        # 4. Construct context block
        context_blocks = []
        for idx, src in enumerate(sources, 1):
            meta = src.get("metadata", {})
            company = meta.get("company_name", meta.get("ticker", "Unknown"))
            qtr = f"{meta.get('quarter', '')} {meta.get('year', '')}".strip()
            speaker = f" (Speaker: {src.get('metadata', {}).get('speaker')})" if meta.get("speaker") else ""
            
            block = f"[Passage {idx} - {company} {qtr}{speaker}]\n{src['text']}"
            context_blocks.append(block)

        context_str = "\n\n".join(context_blocks)
        prompt = SYSTEM_PROMPT.format(context=context_str, question=question.strip())

        # 5. Synthesize grounded answer
        answer_text = self.llm_service.generate_answer(prompt)

        return {
            "question": question,
            "answer": answer_text,
            "sources": sources,
            "retrieval_count": len(sources)
        }
