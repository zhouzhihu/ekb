# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： base_tti.py
    @date：2025/3/30 星期日 23:18 
    @desc:
"""
from abc import abstractmethod

from pydantic import BaseModel


class BaseTextToImage(BaseModel):
    @abstractmethod
    def check_auth(self):
        pass

    @abstractmethod
    def generate_image(self, prompt: str, negative_prompt: str = None):
        pass