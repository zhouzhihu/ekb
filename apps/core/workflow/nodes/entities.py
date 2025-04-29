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


class BaseNodeData(ABC, BaseModel):
    version: str = "1"
    is_result: Optional[bool] = False