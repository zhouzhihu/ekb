# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： __init__.py.py
    @date：2025/3/21 星期五 17:08 
    @desc: Packaging build information
"""
from pydantic import Field
from pydantic_settings import BaseSettings


class PackagingInfo(BaseSettings):
    """
    Packaging build information
    """

    CURRENT_VERSION: str = Field(
        description="EKB version",
        default="1.0.0",
    )

    COMMIT_SHA: str = Field(
        description="SHA-1 checksum of the git commit used to build the app",
        default="",
    )
