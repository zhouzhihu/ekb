# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： __init__.py.py
    @date：2025/3/22 星期六 10:54 
    @desc: Configuration settings for application deployment
"""
from pydantic import Field
from pydantic_settings import BaseSettings

class DeploymentConfig(BaseSettings):
    """
    Configuration settings for application deployment
    """

    APPLICATION_NAME: str = Field(
        description="Name of the application, used for identification and logging purposes",
        default="ekb",
    )

    DEBUG: bool = Field(
        description="Enable debug mode for additional logging and development features",
        default=True,
    )

    DEPLOY_ENV: str = Field(
        description="Deployment environment (e.g., 'PRODUCTION', 'DEVELOPMENT'), default to PRODUCTION",
        default="PRODUCTION",
    )

    TIME_ZONE: str = Field(
        description="Time zone (e.g., 'Asia/Shanghai')",
        default="Asia/Shanghai",
    )

    LANGUAGE_CODE: str = Field(
        description="Language code (e.g., 'zh-CN')",
        default="zh-CN",
    )