# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： tts.py
    @date：2025/3/31 星期一 0:27 
    @desc:
"""
from typing import Dict, Any
from openai import OpenAI

from core.models_provider.__base.base_tts import BaseTextToSpeech
from core.models_provider.model_manager import ModelInstance
from core.models_provider.util.text_util import remove_empty_lines


class XInferenceTextToSpeechModel(ModelInstance, BaseTextToSpeech):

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
        optional_params = {'params': {'voice': '中文女'}}
        return XInferenceTextToSpeechModel(
            model=model_name,
            api_base=model_credential.get('api_base'),
            api_key=model_credential.get('api_key'),
            **optional_params,
        )

    def check_auth(self):
        self.text_to_speech('您好')

    def text_to_speech(self, text):
        client = OpenAI(
            base_url=self.api_base,
            api_key=self.api_key
        )
        # ['中文女', '中文男', '日语男', '粤语女', '英文女', '英文男', '韩语女']
        text = remove_empty_lines(text)
        with client.audio.speech.with_streaming_response.create(
                model=self.model,
                input=text,
                **self.params
        ) as response:
            return response.read()