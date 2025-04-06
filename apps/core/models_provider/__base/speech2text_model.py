# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： speech2text_model.py
    @date：2025/4/6 星期日 20:54 
    @desc:
"""
from abc import abstractmethod

from pydantic import ConfigDict

from core.models_provider.entities.model_entities import ModelType
from core.models_provider.model_manager import EkbModel


class Speech2TextModel(EkbModel):
    """
    Model class for speech2text model.
    """

    model_type: ModelType = ModelType.STT

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @abstractmethod
    def check_auth(self):
        pass

    @abstractmethod
    def speech_to_text(self, audio_file) -> str:
        pass