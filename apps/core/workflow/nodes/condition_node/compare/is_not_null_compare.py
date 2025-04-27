# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： is_not_null_compare.py
    @date：2025/4/27 星期日 16:04 
    @desc:
"""
from typing import List

from core.workflow.nodes.condition_node.compare import Compare


class IsNotNullCompare(Compare):

    def support(self, node_id, fields: List[str], source_value, compare, target_value) -> bool | None:
        if compare == 'is_not_null':
            return True

    def compare(self, source_value, compare, target_value) -> bool:
        return source_value is not None and len(source_value) > 0
