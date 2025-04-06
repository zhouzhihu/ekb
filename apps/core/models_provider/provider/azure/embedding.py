# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： embedding.py
    @date：2025/3/30 星期日 12:21 
    @desc:
"""
from typing import Dict, Any

from langchain_openai import AzureOpenAIEmbeddings

from core.models_provider.__base.text_embedding_model import TextEmbeddingModel


class AzureOpenAIEmbeddingModel(AzureOpenAIEmbeddings, TextEmbeddingModel):
    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return AzureOpenAIEmbeddingModel(
            model=model_name,
            openai_api_key=model_credential.get('api_key'),
            azure_endpoint=model_credential.get('api_base'),
            openai_api_version=model_credential.get('api_version'),
            openai_api_type="azure",
        )