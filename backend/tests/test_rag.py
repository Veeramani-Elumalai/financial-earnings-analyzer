import pytest
from unittest.mock import MagicMock
from app.rag.retriever import TranscriptRetriever
from app.rag.qa_service import QAService
from app.rag.llm import LLMService, extract_text_from_response


def test_extract_text_from_response():
    assert extract_text_from_response("Hello World") == "Hello World"
    assert extract_text_from_response(["Hello", "World"]) == "Hello\nWorld"
    assert extract_text_from_response([{"type": "text", "text": "Part 1"}, {"text": "Part 2"}]) == "Part 1\nPart 2"


def test_retriever_basic_search():
    retriever = TranscriptRetriever()
    results = retriever.retrieve(query="revenue growth", top_k=2)
    assert isinstance(results, list)
    if results:
        assert len(results) <= 2
        assert "document_id" in results[0]
        assert "text" in results[0]
        assert "score" in results[0]


def test_retriever_metadata_filtering():
    retriever = TranscriptRetriever()
    # Query specifically with AAPL filter
    aapl_results = retriever.retrieve(query="iPhone supply chain", ticker="AAPL", quarter="Q4", year=2023)
    for res in aapl_results:
        assert res["metadata"]["ticker"] == "AAPL"
        assert res["metadata"]["quarter"] == "Q4"
        assert res["metadata"]["year"] == 2023

    # Query specifically with MSFT filter
    msft_results = retriever.retrieve(query="Azure OpenAI cloud", ticker="MSFT", quarter="Q4", year=2023)
    for res in msft_results:
        assert res["metadata"]["ticker"] == "MSFT"


def test_qa_service_empty_question():
    qa_service = QAService()
    with pytest.raises(ValueError, match="Question cannot be empty"):
        qa_service.answer_question(question="   ")


def test_qa_service_with_mocked_gemini_llm():
    mock_llm = MagicMock(spec=LLMService)
    mock_llm.is_configured.return_value = True
    mock_llm.generate_answer.return_value = "**Summary**: Management stated revenue grew by 16% to $22.3B."

    qa_service = QAService(llm_service=mock_llm)
    response = qa_service.answer_question(
        question="What was the revenue growth?",
        ticker="AAPL",
        quarter="Q4",
        year=2023
    )

    assert response["question"] == "What was the revenue growth?"
    assert "revenue grew by 16%" in response["answer"]
    assert response["retrieval_count"] > 0
    assert len(response["sources"]) > 0
    # Confirm LLM generate_answer was invoked exactly once
    mock_llm.generate_answer.assert_called_once()


def test_qa_service_unconfigured_gemini_api_key():
    mock_llm = MagicMock(spec=LLMService)
    mock_llm.is_configured.return_value = False

    qa_service = QAService(llm_service=mock_llm)
    response = qa_service.answer_question(
        question="What was revenue growth?",
        ticker="AAPL"
    )

    assert response["error"] == "MISSING_API_KEY"
    assert "Gemini API is not configured" in response["answer"]
    assert len(response["sources"]) > 0  # Retrieval still works!
