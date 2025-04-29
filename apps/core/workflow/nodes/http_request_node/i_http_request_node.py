# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_http_request_node.py
    @date：2025/4/28 星期一 11:35 
    @desc:
"""
from abc import abstractmethod
from typing import Type

from pydantic import BaseModel
from rest_framework import serializers

from core.workflow.i_step_node import INode, NodeResult
from core.workflow.nodes.http_request_node.entities import HttpRequestNodeData


class IHttpRequestNode(INode):

    type = 'http-request-node'

    def get_node_params_serializer_class(self) -> Type[serializers.Serializer] | Type[BaseModel]:
        return HttpRequestNodeData

    def _run(self):
        return self.execute(self.node_params_serializer, **self.flow_params_serializer.data)

    @abstractmethod
    def execute(self, node_data: HttpRequestNodeData, **kwargs) -> NodeResult:
        pass