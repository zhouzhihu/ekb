# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_sql_agent_node.py
    @date：2025/4/30 星期三 11:06 
    @desc:
"""
from abc import abstractmethod
from typing import Type

from pydantic import BaseModel
from rest_framework import serializers

from core.workflow.i_step_node import INode, NodeResult
from core.workflow.nodes.sql_agent_node.entities import DatabaseNodeData


class ISqlAgentNode(INode):
    type = 'sql-agent-node'

    def get_node_params_serializer_class(self) -> Type[serializers.Serializer] | Type[BaseModel]:
        return DatabaseNodeData

    def _run(self):
        return self.execute(node_data=self.node_params_serializer, **self.flow_params_serializer.data)

    @abstractmethod
    def execute(self, node_data: DatabaseNodeData, history_chat_record, stream, chat_id, **kwargs) -> NodeResult:
        pass