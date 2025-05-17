# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： entities.py
    @date：2025/4/30 星期三 11:31 
    @desc:
"""
from typing import Union, Tuple
from pydantic import model_validator, ConfigDict

from core.workflow.nodes.entities import BaseNodeData

class DatabaseNodeData(BaseNodeData):
    # 数据库连接
    db_uri: str
    # 数据库连接配置选项
    config_options: Union[dict | None] = None
    # 指定想要哪些表的结构，具有如下两种情况：
    # 1）当类型为list[str]时，代表直接指定设计表名，可以指定多个；
    # 2）当类型为list[list[str]时，代表是从指定环节获取的变量，第一个list代表多个表名，第二个list里面是字符串数据，第一个字符串是节点ID，第二个字符串是变量名
    table_names_to_use: Union[list[str] | list[list[str]] | None] = None
    # 系统提示信息
    system: Union[str, None] = None
    # 提示信息
    prompt: Union[str | None] = None
    # 示例
    examples: Union[list[Tuple[str, str]] | None] = None
    # 对话类型
    dialogue_type: Union[str, None] = None
    # 对话数量
    dialogue_number: Union[int, None] = None
    # 模型ID
    model_id: Union[str, None] = None
    # 模型参数配置
    model_params_setting: Union[dict | None] = None
    # 模型设置
    model_setting: Union[dict | None] = None

    # pydantic configs
    model_config = ConfigDict(protected_namespaces=())

    @model_validator(mode='after')
    def validate_fields(self):
        if not self.db_uri.strip():
            raise ValueError("db_uri must be a non-empty string")
        if self.dialogue_number is None:
            raise ValueError("dialogue_number is required when type is 'text2sql'")
        if self.model_id is None:
            raise ValueError("model_id is required when type is 'text2sql'")
        if not self.model_id.strip():
            raise ValueError("model_id is must be a non-empty string")
        if self.prompt is None:
            raise ValueError("prompt is required when type is 'text2sql'")
        if not self.prompt.strip():
            raise ValueError("prompt must be a non-empty string")
        return self