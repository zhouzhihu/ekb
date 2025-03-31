# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： llm.py
    @date：2025/3/30 星期日 15:01 
    @desc:
"""
from typing import Dict, Any
from langchain_ollama.chat_models import ChatOllama

from core.models_provider.model_manager import ModelInstance
from core.models_provider.util.url_util import get_base_url


class OllamaChatModel(ModelInstance, ChatOllama):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        api_base = model_credential.get('api_base', '')
        base_url = get_base_url(api_base)
        return OllamaChatModel(model=model_name, base_url=base_url, stream=True, **kwargs)