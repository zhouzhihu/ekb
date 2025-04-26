# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： context_entities.py
    @date：2025/4/16 星期三 22:57 
    @desc:
"""
from typing import Optional

from pydantic import BaseModel


class DocumentContext(BaseModel):
    """
    Model class for document context.
    """

    content: str
    segment_id: str
    score: Optional[float] = None
