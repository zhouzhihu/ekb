# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： auth_base_handle.py
    @date：2025/3/16 星期日 22:46 
    @desc:
"""
from abc import ABC, abstractmethod

class AuthBaseHandler(ABC):
    @abstractmethod
    def support(self, request, token: str, get_token_details):
        pass

    @abstractmethod
    def handle(self, request, token: str, get_token_details):
        pass