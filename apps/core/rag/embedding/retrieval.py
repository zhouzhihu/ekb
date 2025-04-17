# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： retrieval.py
    @date：2025/4/16 星期三 22:29 
    @desc:
"""
from typing import Optional

from pydantic import BaseModel

from dataset.models.data_set import Paragraph


class RetrievalChildChunk(BaseModel):
    """Retrieval segments."""

    id: str
    content: str
    score: float
    position: int


class RetrievalSegments(BaseModel):
    """Retrieval segments."""

    model_config = {"arbitrary_types_allowed": True}
    segment: Paragraph
    child_chunks: Optional[list[RetrievalChildChunk]] = None
    score: Optional[float] = None
