import os
import hashlib
from typing import List
from langchain_core.embeddings import Embeddings


class DeterministicFakeEmbedding(Embeddings):
    """
    A lightweight, zero-dependency embedding implementation for local development and testing.
    Generates deterministic pseudo-vector representations based on text hashing.
    """
    def __init__(self, vector_dim: int = 1536):
        self.vector_dim = vector_dim

    def _embed_text(self, text: str) -> List[float]:
        # Generate a seed from sha256 hash of text
        sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
        vec = []
        for i in range(self.vector_dim):
            # Derive deterministic floating point value between -1.0 and 1.0
            byte_val = int(sha[(i * 2) % len(sha): ((i * 2) % len(sha)) + 2], 16)
            val = (byte_val / 127.5) - 1.0
            vec.append(round(val, 6))
        return vec

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed_text(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_text(text)


def get_embedding_function() -> Embeddings:
    """
    Returns configured embedding provider based on environment.
    Falls back to DeterministicFakeEmbedding if OPENAI_API_KEY is not set.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    if api_key and api_key != "your_openai_api_key_here":
        try:
            from langchain_openai import OpenAIEmbeddings

            return OpenAIEmbeddings(
                openai_api_key=api_key,
                model=embedding_model
            )
        except Exception:
            return DeterministicFakeEmbedding()
    
    # Fallback for local testing without paid API key
    return DeterministicFakeEmbedding()
