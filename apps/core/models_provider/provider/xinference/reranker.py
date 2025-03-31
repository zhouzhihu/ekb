# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： reranker.py
    @date：2025/3/31 星期一 0:33 
    @desc:
"""
from typing import Sequence, Optional, Dict, Any

from langchain_core.callbacks import Callbacks
from langchain_core.documents import BaseDocumentCompressor, Document
from xinference_client.client.restful.restful_client import RESTfulRerankModelHandle

from core.models_provider.model_manager import ModelInstance


class XInferenceRerankerModel(ModelInstance, BaseDocumentCompressor):
    client: Any
    server_url: Optional[str]
    """URL of the xinference server"""
    model_uid: Optional[str]
    """UID of the launched model"""
    api_key: Optional[str]
    top_n: Optional[int] = 3

    def __init__(
            self, server_url: Optional[str] = None, model_uid: Optional[str] = None, top_n=3,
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

        super().__init__()

        if server_url is None:
            raise ValueError("Please provide server URL")

        if model_uid is None:
            raise ValueError("Please provide the model UID")

        self.server_url = server_url

        self.model_uid = model_uid

        self.api_key = api_key

        self.client = RESTfulClient(server_url, api_key)

        self.top_n = top_n

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return XInferenceRerankerModel(
            server_url=model_credential.get('api_base'),
            model_uid=model_name,
            api_key=model_credential.get('api_key'),
            top_n=kwargs.get('top_n', 3)
        )

    def compress_documents(self, documents: Sequence[Document], query: str, callbacks: Optional[Callbacks] = None) -> \
    Sequence[Document]:
        if documents is None or len(documents) == 0:
            return []
        model: RESTfulRerankModelHandle = self.client.get_model(self.model_uid)
        res = model.rerank([document.page_content for document in documents], query, self.top_n, return_documents=True)
        return [Document(page_content=d.get('document', {}).get('text'),
                         metadata={'relevance_score': d.get('relevance_score')}) for d in res.get('results', [])]