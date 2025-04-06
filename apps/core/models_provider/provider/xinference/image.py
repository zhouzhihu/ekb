# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： image.py
    @date：2025/3/31 星期一 0:27 
    @desc:
"""
from typing import Dict, Any

from core.models_provider.__base.base_chat_open_ai import BaseChatOpenAI
from core.models_provider.__base.large_language_model import LargeLanguageModel


class XinferenceImageModel(BaseChatOpenAI, LargeLanguageModel):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        return XinferenceImageModel(
            model_name=model_name,
            openai_api_base=model_credential.get('api_base'),
            openai_api_key=model_credential.get('api_key'),
            # stream_options={"include_usage": True},
            streaming=True,
            stream_usage=True,
            **kwargs,
        )