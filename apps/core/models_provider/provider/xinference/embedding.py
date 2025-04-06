# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： embedding.py
    @date：2025/3/31 星期一 0:27 
    @desc:
"""
from typing import Dict, Any, Optional

from langchain_core.embeddings import Embeddings

from core.models_provider.__base.text_embedding_model import TextEmbeddingModel


class XinferenceEmbeddingModel(Embeddings, TextEmbeddingModel):
    client: Any
    server_url: Optional[str]
    """URL of the xinference server"""
    model_uid: Optional[str]
    """UID of the launched model"""

    def __init__(
            self, server_url: Optional[str] = None, model_uid: Optional[str] = None,
            api_key: Optional[str] = None
    ):
        try:
            from xinference.client import RESTfulClient
        except ImportError:
            try:
                from xinference_client import RESTfulClient
            except ImportError as e:
                raise ImportError(
                    "Could not import RESTfulClient from xinference. Please install it"
                    " with `pip install xinference` or `pip install xinference_client`."
                ) from e

        if server_url is None:
            raise ValueError("Please provide server URL")

        if model_uid is None:
            raise ValueError("Please provide the model UID")

        self.server_url = server_url

        self.model_uid = model_uid

        self.api_key = api_key

        self.client = RESTfulClient(server_url, api_key)

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return XinferenceEmbeddingModel(
            model_uid=model_name,
            server_url=model_credential.get('api_base'),
            api_key=model_credential.get('api_key'),
        )

    def embed_query(self, text: str) -> list[float]:
        """Embed a query of documents using Xinference.
                Args:
                    text: The text to embed.
                Returns:
                    Embeddings for the text.
                """

        model = self.client.get_model(self.model_uid)

        embedding_res = model.create_embedding(text)

        embedding = embedding_res["data"][0]["embedding"]

        return list(map(float, embedding))

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embed a list of documents using Xinference.
                Args:
                    texts: The list of texts to embed.
                Returns:
                    List of embeddings, one for each text.
                """

        model = self.client.get_model(self.model_uid)

        embeddings = [
            model.create_embedding(text)["data"][0]["embedding"] for text in texts
        ]
        return [list(map(float, e)) for e in embeddings]