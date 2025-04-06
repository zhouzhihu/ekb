# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： llm.py
    @date：2025/3/31 星期一 0:26 
    @desc:
"""
from typing import Dict, Any

from core.models_provider.__base.base_chat_open_ai import BaseChatOpenAI
from core.models_provider.__base.large_language_model import LargeLanguageModel
from core.models_provider.util.url_util import get_base_url


class XinferenceChatModel(BaseChatOpenAI, LargeLanguageModel):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        api_base = model_credential.get('api_base', '')
        base_url = get_base_url(api_base)
        base_url = base_url if base_url.endswith('/v1') else (base_url + '/v1')
        return XinferenceChatModel(
            model=model_name,
            openai_api_base=base_url,
            openai_api_key=model_credential.get('api_key'),
            **kwargs
        )