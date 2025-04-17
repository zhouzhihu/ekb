# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： llm_entities.py
    @date：2025/4/16 星期三 17:44 
    @desc:
"""
from enum import StrEnum


class LLMMode(StrEnum):
    """
    Enum class for large language model mode.
    """

    COMPLETION = "completion"
    CHAT = "chat"

    @classmethod
    def value_of(cls, value: str) -> "LLMMode":
        """
        Get value of given mode.

        :param value: mode value
        :return: mode
        """
        for mode in cls:
            if mode.value == value:
                return mode
        raise ValueError(f"invalid mode value {value}")