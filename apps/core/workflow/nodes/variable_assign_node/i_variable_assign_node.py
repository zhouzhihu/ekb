# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： i_variable_assign_node.py
    @date：2025/5/21 星期三 10:40 
    @desc:
"""

from typing import Type

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from core.utils.field_message import ErrMessage
from core.workflow.i_step_node import INode, NodeResult


class VariableAssignNodeParamsSerializer(serializers.Serializer):
    variable_list = serializers.ListField(required=True,
                                          error_messages=ErrMessage.list(_("Reference Field")))


class IVariableAssignNode(INode):
    type = 'variable-assign-node'

    def get_node_params_serializer_class(self) -> Type[serializers.Serializer]:
        return VariableAssignNodeParamsSerializer

    def _run(self):
        return self.execute(**self.node_params_serializer.data, **self.flow_params_serializer.data)

    def execute(self, variable_list, stream, **kwargs) -> NodeResult:
        pass
