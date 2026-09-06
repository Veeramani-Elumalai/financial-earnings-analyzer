import os
import logging
from typing import Optional
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model_name = os.getenv("OPENAI_MODEL", os.getenv("LLM_MODEL", "gpt-4o-mini"))
        self._llm: Optional[ChatOpenAI] = None

        if self.is_configured():
            try:
                self._llm = ChatOpenAI(
                    openai_api_key=self.api_key,
                    model_name=self.model_name,
                    temperature=0.1
                )
            except Exception as e:
                logger.warning(f"Failed to initialize ChatOpenAI: {e}")

    def is_configured(self) -> bool:
        """Returns True if a non-placeholder OPENAI_API_KEY is present in environment."""
        return bool(
            self.api_key 
            and self.api_key.strip() 
            and self.api_key != "your_openai_api_key_here"
        )

    def generate_answer(self, prompt: str) -> str:
        """
        Sends prompt to OpenAI Chat model and returns completion text.
        Raises ValueError if OPENAI_API_KEY is not configured.
        """
        if not self.is_configured():
            raise ValueError(
                "AI analysis is not configured. Add OPENAI_API_KEY to backend/.env and restart the backend."
            )

        if not self._llm:
            self._llm = ChatOpenAI(
                openai_api_key=self.api_key,
                model_name=self.model_name,
                temperature=0.1
            )

        try:
            response = self._llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise RuntimeError(f"LLM synthesis error: {str(e)}")
