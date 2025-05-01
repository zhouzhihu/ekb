# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： entities.py
    @date：2025/4/30 星期三 11:31 
    @desc:
"""
from typing import Literal, Union

from pydantic import model_validator

from core.workflow.nodes.entities import BaseNodeData


class DatabaseNodeData(BaseNodeData):
    # 类型：sql:执行sql,schema:获取表结构信息
    type: Literal["sql", "schema"]
    # 数据库连接
    db_uri: str
    # 数据库连接配置选项
    config_options: Union[dict | None] = None
    # SQL 查询语句
    query: Union[str | None] = None
    # 模式
    db_schema: Union[str | None] = None
    # 指定想要哪些表的结构
    tables: Union[list[str] | None] = None
    # 选择输出格式
    format: Union[Literal["json", "md", "csv", "yaml", "xlsx", "html"] | None] = None

    @model_validator(mode='after')
    def validate_fields(self):
        # 验证 db_uri 不能为空字符串
        if not self.db_uri.strip():
            raise ValueError("db_uri must be a non-empty string")

        # 根据 type 进行条件验证
        if self.type == "sql":
            if self.query is None:
                raise ValueError("query is required when type is 'sql'")
            if self.format is None:
                raise ValueError("format is required when type is 'sql'")
            if not self.query.strip():
                raise ValueError("query must be a non-empty string")

        elif self.type == "schema":
            if self.tables is None:
                raise ValueError("tables is required when type is 'schema'")
            if len(self.tables) == 0:
                raise ValueError("tables must contain at least one table name")

        return self