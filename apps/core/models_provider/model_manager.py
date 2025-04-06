# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model_manager.py
    @date：2025/3/27 星期四 8:49 
    @desc:
"""
from abc import abstractmethod
from typing import Dict, Type, Any

from pydantic import BaseModel, Field, ConfigDict

from core.cache.mem_cache import MemCache
from core.models_provider.entities.model_entities import ModelType


class EkbModel(BaseModel):

    model_type: ModelType = Field(description="Model type")

    """
    Super Model Instance
    """
    @staticmethod
    def is_cache_model() -> bool:
        """
        is cache model
        :return:
        """
        return False

    @staticmethod
    @abstractmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        raise NotImplementedError("subclass must implement the create method")

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

class ModelFactory:
    """
    Provider factory
    """
    _registry: Dict[str, Dict[str, Type[EkbModel]]] = {}

    @classmethod
    def register_model(cls, provider: str, model_type: ModelType, model_instance_class: Type[EkbModel]):
        model_type_name = model_type.name
        if not issubclass(model_instance_class, EkbModel):
            raise TypeError(f"{model_instance_class.__name__} must inherit ModelInstance")
        if not hasattr(model_instance_class, 'create'):
            raise AttributeError(f"{model_instance_class.__name__} lack of generate method")
        if provider not in cls._registry:
            cls._registry[provider] = {}
        cls._registry[provider][model_type_name] = model_instance_class

    @classmethod
    def get_model(cls, provider: str, model_type: str) -> Type[EkbModel]:
        if provider not in cls._registry:
            raise ValueError(f"{provider} must be registered")
        models = cls._registry[provider]
        if model_type not in models:
            raise ValueError(f"{provider} does not have {model_type} model")
        model_cls = (
            cls._registry
            .get(provider, {})
            .get(model_type)
        )
        if not model_cls:
            raise ValueError("can not create {model_type} model")
        return model_cls


import time
import threading

lock = threading.Lock()
class ModelManage:
    cache = MemCache('model', {})
    up_clear_time = time.time()

    @staticmethod
    def get_model(_id, get_model):
        # 获取锁
        lock.acquire()
        try:
            model_instance = ModelManage.cache.get(_id)
            if model_instance is None or not model_instance.is_cache_model():
                model_instance = get_model(_id)
                ModelManage.cache.set(_id, model_instance, timeout=60 * 30)
                return model_instance
            # 续期
            ModelManage.cache.touch(_id, timeout=60 * 30)
            ModelManage.clear_timeout_cache()
            return model_instance
        finally:
            # 释放锁
            lock.release()

    @staticmethod
    def clear_timeout_cache():
        if time.time() - ModelManage.up_clear_time > 60:
            ModelManage.cache.clear_timeout_data()

    @staticmethod
    def delete_key(_id):
        if ModelManage.cache.has_key(_id):
            ModelManage.cache.delete(_id)