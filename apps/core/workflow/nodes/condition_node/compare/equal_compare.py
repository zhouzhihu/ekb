# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： equal_compare.py
    @date：2025/4/27 星期日 16:03 
    @desc:
"""
from typing import List

from core.workflow.nodes.condition_node.compare import Compare


class EqualCompare(Compare):

    def support(self, node_id, fields: List[str], source_value, compare, target_value) -> bool | None:
        if compare == 'eq':
            return True

    def compare(self, source_value, compare, target_value) -> bool:
        return str(source_value) == str(target_value)