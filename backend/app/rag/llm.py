import os
import logging
from typing import Optional, Any

logger = logging.getLogger(__name__)


def extract_text_from_response(content: Any) -> str:
    """
    Safely extracts string text from LangChain or Google Gemini responses.
    Handles str, list of strings, list of content dicts/objects, or response objects.
    """
    if not content:
        return ""
    
    if isinstance(content, str):
        return content.strip()
    
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                if "text" in item and item["text"]:
                    parts.append(str(item["text"]))
                elif "content" in item and item["content"]:
                    parts.append(str(item["content"]))
            elif hasattr(item, "text") and item.text:
                parts.append(str(item.text))
            else:
                parts.append(str(item))
        return "\n".join(parts).strip()
    
    if hasattr(content, "text") and content.text:
        return str(content.text).strip()
        
    return str(content).strip()


class LLMService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self._llm = None

    def is_configured(self) -> bool:
        """Returns True if a valid non-placeholder GEMINI_API_KEY is present."""
        return bool(
            self.api_key 
            and self.api_key.strip() 
            and self.api_key != "your_gemini_api_key_here"
        )

    def _get_client(self):
        if self._llm is None and self.is_configured():
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI
                self._llm = ChatGoogleGenerativeAI(
                    google_api_key=self.api_key,
                    model=self.model_name,
                    temperature=0.1
                )
            except Exception as e:
                logger.warning(f"Failed to initialize ChatGoogleGenerativeAI: {e}")
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=self.api_key)
                    self._llm = genai.GenerativeModel(self.model_name)
                except Exception as ex:
                    logger.error(f"Failed to initialize google.generativeai: {ex}")
        return self._llm

    def generate_answer(self, prompt: str) -> str:
        """
        Sends prompt to Google Gemini model and returns response text.
        Raises ValueError if GEMINI_API_KEY is not configured.
        """
        if not self.is_configured():
            raise ValueError(
                "Gemini API is not configured. Add GEMINI_API_KEY to backend/.env."
            )

        client = self._get_client()
        if not client:
            raise RuntimeError("Gemini model client could not be initialized.")

        try:
            # LangChain model invocation
            if hasattr(client, "invoke"):
                response = client.invoke(prompt)
                raw_content = getattr(response, "content", response)
                return extract_text_from_response(raw_content)
            # Native SDK fallback
            elif hasattr(client, "generate_content"):
                response = client.generate_content(prompt)
                raw_content = getattr(response, "text", response)
                return extract_text_from_response(raw_content)
            else:
                raise RuntimeError("Unsupported Gemini client interface.")
        except Exception as e:
            logger.error(f"Gemini LLM generation failed: {e}")
            raise RuntimeError(f"Gemini API error: {str(e)}")
