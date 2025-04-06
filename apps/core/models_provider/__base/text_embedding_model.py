# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： text_embedding_model.py
    @date：2025/4/6 星期日 17:31 
    @desc:
"""
from abc import abstractmethod
from typing import List
from pydantic import ConfigDict

from core.models_provider.__base.tokenizers.gpt2_tokenzier import GPT2Tokenizer
from core.models_provider.entities.model_entities import ModelType
from core.models_provider.model_manager import EkbModel


class TextEmbeddingModel(EkbModel):
    """
    Model class for text embedding model.
    """

    model_type: ModelType = ModelType.EMBEDDING

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @abstractmethod
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        pass

    @abstractmethod
    def embed_query(self, text: str) -> List[float]:
        pass

    def get_text_embedding_num_tokens(self, texts: list[str]) -> list[int]:
        return [GPT2Tokenizer.get_num_tokens(m) for m in texts]