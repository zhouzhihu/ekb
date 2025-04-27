# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： not_contain_compare.py
    @date：2025/4/27 星期日 16:07 
    @desc:
"""
from typing import List

from core.workflow.nodes.condition_node.compare import Compare


class NotContainCompare(Compare):

    def support(self, node_id, fields: List[str], source_value, compare, target_value) -> bool | None:
        if compare == 'not_contain':
            return True

    def compare(self, source_value, compare, target_value) -> bool:
        if isinstance(source_value, str):
            return str(target_value) not in source_value
        return not any([str(item) == str(target_value) for item in source_value])
