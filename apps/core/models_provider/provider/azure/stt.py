# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： stt.py
    @date：2025/3/30 星期日 23:23 
    @desc:
"""
import io
from typing import Dict, Any

from openai import AzureOpenAI

from core.models_provider.__base.base_stt import BaseSpeechToText
from core.models_provider.model_manager import ModelInstance


class AzureOpenAISpeechToTextModel(ModelInstance, BaseSpeechToText):
    api_base: str
    api_key: str
    api_version: str
    model: str

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_key = kwargs.get('api_key')
        self.api_base = kwargs.get('api_base')
        self.api_version = kwargs.get('api_version')

    @staticmethod
    def create(model_name, model_credential: Dict[str, Any], **kwargs):
        optional_params = {}
        if 'max_tokens' in kwargs and kwargs['max_tokens'] is not None:
            optional_params['max_tokens'] = kwargs['max_tokens']
        if 'temperature' in kwargs and kwargs['temperature'] is not None:
            optional_params['temperature'] = kwargs['temperature']
        return AzureOpenAISpeechToTextModel(
            model=model_name,
            api_base=model_credential.get('api_base'),
            api_key=model_credential.get('api_key'),
            api_version=model_credential.get('api_version'),
            **optional_params,
        )

    def check_auth(self):
        client = AzureOpenAI(
            azure_endpoint=self.api_base,
            api_key=self.api_key,
            api_version=self.api_version
        )
        response_list = client.models.with_raw_response.list()
        # print(response_list)

    def speech_to_text(self, audio_file):
        client = AzureOpenAI(
            azure_endpoint=self.api_base,
            api_key=self.api_key,
            api_version=self.api_version
        )
        audio_data = audio_file.read()
        buffer = io.BytesIO(audio_data)
        buffer.name = "file.mp3"  # this is the important line
        res = client.audio.transcriptions.create(model=self.model, language="zh", file=buffer)
        return res.text