# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： reranker.py
    @date：2025/3/31 星期一 0:33 
    @desc:
"""
from typing import Sequence, Optional, Dict, Any
from langchain_core.documents import Document
from xinference_client.client.restful.restful_client import RESTfulRerankModelHandle

from core.models_provider.__base.rerank_model import RerankModel


class XInferenceRerankerModel(RerankModel):
    server_url: Optional[str]
    api_key: Optional[str]

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return XInferenceRerankerModel(server_url=model_credential.get('server_url'), api_key=model_credential.get('api_key'))

    def invoke(
            self,
            query: str,
            docs: list[str],
            score_threshold: Optional[float] = None,
            top_n: Optional[int] = None,
    ) -> Sequence[Document]:
        client: Any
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

        client = RESTfulClient(self.server_url, self.api_key)
        model: RESTfulRerankModelHandle = client.get_model(self.model_uid)
        res = model.rerank(docs, query, top_n, return_documents=True)
        return [Document(page_content=d.get('document', {}).get('text'),
                         metadata={'relevance_score': d.get('relevance_score')}) for d in res.get('results', [])]