# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： entities.py
    @date：2025/4/29 星期二 11:39 
    @desc:
"""
from abc import ABC
from typing import Optional
from pydantic import BaseModel

class RetryConfig(BaseModel):
    """node retry config"""

    max_retries: int = 0  # max retry times
    retry_interval: int = 0  # retry interval in milliseconds
    retry_enabled: bool = False  # whether retry is enabled

    @property
    def retry_interval_seconds(self) -> float:
        return self.retry_interval / 1000

class BaseNodeData(ABC, BaseModel):
    version: str = "1"
    is_result: Optional[bool] = False
    retry_config: RetryConfig = RetryConfig()