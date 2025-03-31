# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： tti.py
    @date：2025/3/31 星期一 0:27 
    @desc:
"""
from typing import Dict, Any

from core.models_provider.__base.base_tti import BaseTextToImage
from core.models_provider.model_manager import ModelInstance


class XinferenceTextToImageModel(ModelInstance, BaseTextToImage):
    api_base: str
    api_key: str
    model: str
    params: dict

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_key = kwargs.get('api_key')
        self.api_base = kwargs.get('api_base')
        self.model = kwargs.get('model')
        self.params = kwargs.get('params')

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        optional_params = {'params': {'size': '1024x1024', 'quality': 'standard', 'n': 1}}
        for key, value in kwargs.items():
            optional_params['params'][key] = value
        return XinferenceTextToImageModel(
            model=model_name,
            api_base=model_credential.get('api_base'),
            api_key=model_credential.get('api_key'),
            **optional_params,
        )

    def check_auth(self):
        pass

    def generate_image(self, prompt: str, negative_prompt: str = None):
        pass