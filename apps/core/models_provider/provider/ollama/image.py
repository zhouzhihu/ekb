# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： image.py
    @date：2025/3/30 星期日 15:01 
    @desc:
"""
from typing import Dict, Any

from core.models_provider.__base.base_chat_open_ai import BaseChatOpenAI
from core.models_provider.__base.large_language_model import LargeLanguageModel
from core.models_provider.util.url_util import get_base_url


class OllamaImageModel(BaseChatOpenAI, LargeLanguageModel):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        api_base = model_credential.get('api_base', '')
        base_url = get_base_url(api_base)
        base_url = base_url if base_url.endswith('/v1') else (base_url + '/v1')
        return OllamaImageModel(
            model_name=model_name,
            openai_api_base=base_url,
            openai_api_key=model_credential.get('api_key'),
            # stream_options={"include_usage": True},
            streaming=True,
            stream_usage=True,
            **kwargs,
        )