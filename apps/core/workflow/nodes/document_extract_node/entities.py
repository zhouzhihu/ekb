# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： entities.py
    @date：2025/4/29 星期二 15:30 
    @desc:
"""

from core.workflow.nodes.entities import BaseNodeData


class DocumentExtractorNodeData(BaseNodeData):
    document_list: list[str]
