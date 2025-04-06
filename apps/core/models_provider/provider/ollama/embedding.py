# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： embedding.py
    @date：2025/3/30 星期日 15:01 
    @desc:
"""
from typing import Dict, Any, List
from langchain_community.embeddings import OllamaEmbeddings

from core.models_provider.__base.text_embedding_model import TextEmbeddingModel


class OllamaEmbeddingModel(OllamaEmbeddings, TextEmbeddingModel):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return OllamaEmbeddingModel(
            model=model_name,
            base_url=model_credential.get('api_base'),
        )

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed documents using an Ollama deployed embedding model.

        Args:
            texts: The list of texts to embed.

        Returns:
            List of embeddings, one for each text.
        """
        instruction_pairs = [f"{text}" for text in texts]
        embeddings = self._embed(instruction_pairs)
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        """Embed a query using a Ollama deployed embedding model.

        Args:
            text: The text to embed.

        Returns:
            Embeddings for the text.
        """
        instruction_pair = f"{text}"
        embedding = self._embed([instruction_pair])[0]
        return embedding