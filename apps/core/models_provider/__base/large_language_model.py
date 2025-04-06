# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： large_language_model.py
    @date：2025/4/5 星期六 17:02 
    @desc:
"""
from abc import abstractmethod
from typing import List, Optional, Any
from collections.abc import Iterator, Sequence
from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import BaseMessage, BaseMessageChunk, get_buffer_string
from langchain_core.runnables import RunnableConfig
from pydantic import ConfigDict

from core.models_provider.__base.tokenizers.gpt2_tokenzier import GPT2Tokenizer
from core.models_provider.entities.model_entities import ModelType
from core.models_provider.model_manager import EkbModel


class LargeLanguageModel(EkbModel):
    """
    Model class for large language model.
    """

    model_type: ModelType = ModelType.LLM

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @abstractmethod
    def invoke(
            self,
            input: LanguageModelInput,
            config: Optional[RunnableConfig] = None,
            *,
            stop: Optional[List[str]] = None,
            **kwargs: Any,
    ) -> BaseMessage:
        pass

    @abstractmethod
    def stream(
            self,
            input: LanguageModelInput,
            config: Optional[RunnableConfig] = None,
            *,
            stop: Optional[list[str]] = None,
            **kwargs: Any,
    ) -> Iterator[BaseMessageChunk]:
        pass

    def get_num_tokens_from_messages(
            self,
            messages: list[BaseMessage],
            tools: Optional[Sequence] = None,
    ) -> int:
        return sum([GPT2Tokenizer.get_num_tokens(get_buffer_string([m])) for m in messages])

    def get_num_tokens(self, text: str) -> int:
        return GPT2Tokenizer.get_num_tokens(text)
