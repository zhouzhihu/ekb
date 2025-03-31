# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_tts.py
    @date：2025/3/30 星期日 23:18 
    @desc:
"""
from abc import abstractmethod

from pydantic import BaseModel


class BaseTextToSpeech(BaseModel):
    @abstractmethod
    def check_auth(self):
        pass

    @abstractmethod
    def text_to_speech(self, text):
        pass