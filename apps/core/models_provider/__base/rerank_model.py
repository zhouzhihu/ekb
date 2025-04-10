# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： rerank_model.py
    @date：2025/4/6 星期日 17:31 
    @desc:
"""
from abc import abstractmethod
from typing import Sequence, Optional
from langchain_core.documents import Document
from pydantic import ConfigDict

from core.models_provider.entities.model_entities import ModelType
from core.models_provider.model_manager import EkbModel


class RerankModel(EkbModel):
    """
    Base Model class for rerank model.
    """

    model_type: ModelType = ModelType.RERANKER

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @abstractmethod
    def invoke(
        self,
        query: str,
        docs: list[str],
        score_threshold: Optional[float] = None,
        top_n: Optional[int] = None,
    ) -> Sequence[Document]:
        pass