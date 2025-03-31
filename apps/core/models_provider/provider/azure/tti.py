# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： tti.py
    @date：2025/3/30 星期日 23:36 
    @desc:
"""
from typing import Dict, Any
from openai import AzureOpenAI

from core.models_provider.__base.base_tti import BaseTextToImage
from core.models_provider.model_manager import ModelInstance


class AzureOpenAITextToImageModel(ModelInstance, BaseTextToImage):
    api_base: str
    api_key: str
    api_version: str
    model: str
    params: dict

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_key = kwargs.get('api_key')
        self.api_base = kwargs.get('api_base')
        self.api_version = kwargs.get('api_version')
        self.model = kwargs.get('model')
        self.params = kwargs.get('params')

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        optional_params = {'params': {'size': '1024x1024', 'quality': 'standard', 'n': 1}}
        for key, value in kwargs.items():
            optional_params['params'][key] = value
        return AzureOpenAITextToImageModel(
            model=model_name,
            api_base=model_credential.get('api_base'),
            api_key=model_credential.get('api_key'),
            api_version=model_credential.get('api_version'),
            **optional_params,
        )

    def check_auth(self):
        chat = AzureOpenAI(api_key=self.api_key, azure_endpoint=self.api_base, api_version=self.api_version)
        response_list = chat.models.with_raw_response.list()

        # self.generate_image('生成一个小猫图片')

    def generate_image(self, prompt: str, negative_prompt: str = None):
        chat = AzureOpenAI(api_key=self.api_key, azure_endpoint=self.api_base, api_version=self.api_version)
        res = chat.images.generate(model=self.model, prompt=prompt, **self.params)
        file_urls = []
        for content in res.data:
            url = content.url
            file_urls.append(url)

        return file_urls