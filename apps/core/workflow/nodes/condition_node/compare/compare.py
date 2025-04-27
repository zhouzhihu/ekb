# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： compare.py
    @date：2025/4/27 星期日 15:59 
    @desc:
"""
from abc import abstractmethod
from typing import List


class Compare:
    @abstractmethod
    def support(self, node_id, fields: List[str], source_value, compare, target_value) -> bool | None:
        pass

    @abstractmethod
    def compare(self, source_value, compare, target_value) -> bool:
        pass