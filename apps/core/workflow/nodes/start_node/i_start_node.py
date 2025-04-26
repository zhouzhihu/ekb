# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_start_node.py
    @date：2025/4/24 星期四 10:19 
    @desc:
"""
from core.workflow.i_step_node import INode, NodeResult


class IStarNode(INode):
    type = 'start-node'

    def _run(self):
        return self.execute(**self.flow_params_serializer.data)

    def execute(self, question, **kwargs) -> NodeResult:
        pass
