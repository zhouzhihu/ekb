# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： rerank_type.py
    @date：2025/4/10 星期四 9:02 
    @desc:
"""
from enum import StrEnum


class RerankMode(StrEnum):
    RERANKING_MODEL = "reranking_model"
    WEIGHTED_SCORE = "weighted_score"
