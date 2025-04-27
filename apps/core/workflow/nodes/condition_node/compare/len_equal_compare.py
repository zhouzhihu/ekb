# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： len_equal_compare.py
    @date：2025/4/27 星期日 16:06 
    @desc:
"""
from typing import List

from core.workflow.nodes.condition_node.compare import Compare


class LenEqualCompare(Compare):

    def support(self, node_id, fields: List[str], source_value, compare, target_value) -> bool | None:
        if compare == 'len_eq':
            return True

    def compare(self, source_value, compare, target_value) -> bool:
        try:
            return len(source_value) == int(target_value)
        except Exception as e:
            return False
