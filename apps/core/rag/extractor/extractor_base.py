# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： extractor_base.py
    @date：2025/4/3 星期四 14:33 
    @desc:
"""
from abc import ABC, abstractmethod


class BaseExtractor(ABC):
    """Interface for extract files."""

    @abstractmethod
    def extract(self):
        raise NotImplementedError