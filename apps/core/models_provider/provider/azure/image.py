# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： image.py
    @date：2025/3/30 星期日 12:26 
    @desc:
"""
from typing import Dict, Any

from langchain_openai import AzureChatOpenAI

from core.models_provider.__base.large_language_model import LargeLanguageModel


class AzureOpenAIImage(AzureChatOpenAI, LargeLanguageModel):
    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return AzureOpenAIImage(
            model_name=model_name,
            openai_api_key=model_credential.get('api_key'),
            azure_endpoint=model_credential.get('api_base'),
            openai_api_version=model_credential.get('api_version'),
            openai_api_type="azure",
            streaming=True,
            **kwargs,
        )