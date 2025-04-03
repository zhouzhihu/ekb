# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： opendal_storage_config.py
    @date：2025/4/3 星期四 11:13 
    @desc:
"""
from pydantic import Field
from pydantic_settings import BaseSettings


class OpenDALStorageConfig(BaseSettings):
    OPENDAL_SCHEME: str = Field(
        default="fs",
        description="OpenDAL scheme.",
    )
