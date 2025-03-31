# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model_entities.py
    @date：2025/3/26 星期三 10:36 
    @desc:
"""
from enum import Enum
from typing import Optional, List, Any
from pydantic import ConfigDict, BaseModel


class ModelType(Enum):
    """
    Enum class for model type.
    """
    LLM = 'LLM'
    EMBEDDING = 'EMBEDDING'
    STT = 'STT'
    TTS = 'TTS'
    IMAGE = 'IMAGE'
    TTI = 'TTI'
    RERANKER = 'RERANKER'

class ProviderModel(BaseModel):
    """
    Model class for provider model.
    """
    name: str
    desc: str
    model_type: ModelType
    model_config = ConfigDict(protected_namespaces=(), extra='allow', use_enum_values=True)

    def __init__(self, **data: dict):
        super().__init__(**data)

class ModelEntity(ProviderModel):
    """
    Model class for AI model.
    """
    parameter_rules: Optional[List[Any]] = []
    model_config = ConfigDict(protected_namespaces=())

    def __init__(self, **data: dict):
        super().__init__(**data)

class ProviderModelParams(BaseModel):
    """
    Model class for provider model parameters.
    """
