# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： llm.py
    @date：2025/3/29 星期六 20:38 
    @desc:
"""
from typing import Dict, Any
from langchain_openai import AzureChatOpenAI

from core.models_provider.__base.large_language_model import LargeLanguageModel


class AzureChatModel(AzureChatOpenAI, LargeLanguageModel):

    @staticmethod
    def create(model_name: str, model_credential: Dict[str, Any], **kwargs):
        return AzureChatModel(
            azure_endpoint=model_credential.get('api_base'),
            model_name=model_name,
            openai_api_version=model_credential.get('api_version', '2024-02-15-preview'),
            deployment_name=model_credential.get('deployment_name'),
            openai_api_key=model_credential.get('api_key'),
            openai_api_type="azure",
            streaming=True,
            **kwargs,
        )

