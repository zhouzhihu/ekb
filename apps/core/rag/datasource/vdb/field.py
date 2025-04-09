# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： field.py
    @date：2025/4/9 星期三 11:37 
    @desc:
"""
from enum import Enum


class Field(Enum):
    CONTENT_KEY = "page_content"
    METADATA_KEY = "metadata"
    GROUP_KEY = "group_id"
    VECTOR = "vector"
    # Sparse Vector aims to support full text search
    SPARSE_VECTOR = "sparse_vector"
    TEXT_KEY = "text"
    PRIMARY_KEY = "id"
    DOC_ID = "metadata.doc_id"
    DOCUMENT_ID = "metadata.document_id"
