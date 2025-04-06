# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： llm.py
    @date：2025/3/30 星期日 15:01 
    @desc:
"""
from collections.abc import Sequence
from typing import Dict, Any, Optional

from langchain_core.messages import BaseMessage
from langchain_ollama.chat_models import ChatOllama

from core.models_provider.__base.large_language_model import LargeLanguageModel
from core.models_provider.util.url_util import get_base_url


class OllamaChatModel(ChatOllama, LargeLanguageModel):

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        api_base = model_credential.get('api_base', '')
        base_url = get_base_url(api_base)
        return OllamaChatModel(model=model_name, base_url=base_url, **kwargs)

    def get_num_tokens_from_messages(
            self,
            messages: list[BaseMessage],
            tools: Optional[Sequence] = None,
    ) -> int:
        return LargeLanguageModel.get_num_tokens_from_messages(self, messages=messages)

    def get_num_tokens(self, text: str) -> int:
        return LargeLanguageModel.get_num_tokens(self, text)