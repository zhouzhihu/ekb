# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： index_type.py
    @date：2025/4/7 星期一 10:08 
    @desc:
"""
from enum import StrEnum


class IndexType(StrEnum):
    PARAGRAPH_INDEX = "text_model"
    QA_INDEX = "qa_model"
    PARENT_CHILD_INDEX = "hierarchical_model"