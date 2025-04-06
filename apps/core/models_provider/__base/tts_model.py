# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： tts_model.py
    @date：2025/4/6 星期日 20:55 
    @desc:
"""
from abc import abstractmethod

from pydantic import ConfigDict

from core.models_provider.entities.model_entities import ModelType
from core.models_provider.model_manager import EkbModel


class TTSModel(EkbModel):
    """
    Model class for TTS model.
    """

    model_type: ModelType = ModelType.TTS

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @abstractmethod
    def check_auth(self):
        pass

    @abstractmethod
    def text_to_speech(self, text) -> bytes:
        pass