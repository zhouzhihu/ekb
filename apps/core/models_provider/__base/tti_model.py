# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： tti_model.py
    @date：2025/4/6 星期日 21:41 
    @desc:
"""
from abc import abstractmethod

from pydantic import ConfigDict

from core.models_provider.entities.model_entities import ModelType
from core.models_provider.model_manager import EkbModel


class TTIModel(EkbModel):
    """
    Model class for TTS model.
    """

    model_type: ModelType = ModelType.TTI

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @abstractmethod
    def check_auth(self):
        pass

    @abstractmethod
    def generate_image(self, prompt: str, negative_prompt: str = None) -> list[str]:
        pass