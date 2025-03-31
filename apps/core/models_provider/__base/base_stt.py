# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_stt.py
    @date：2025/3/30 星期日 23:17 
    @desc:
"""
from abc import abstractmethod

from pydantic import BaseModel


class BaseSpeechToText(BaseModel):
    @abstractmethod
    def check_auth(self):
        pass

    @abstractmethod
    def speech_to_text(self, audio_file):
        pass