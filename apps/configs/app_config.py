# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： app_config.py
    @date：2025/3/22 星期六 12:15 
    @desc:
"""
from pydantic_settings import SettingsConfigDict

from .feature import FeatureConfig
from .packaging import PackagingInfo
from .deploy import DeploymentConfig
from .extra import ExtraServiceConfig
from .middleware import MiddlewareConfig

class EkbConfig(
    # Packaging info
    PackagingInfo,
    # Deployment configs
    DeploymentConfig,
    # Feature configs
    FeatureConfig,
    # Middleware configs
    MiddlewareConfig,
    # Extra service configs
    ExtraServiceConfig,
):
    model_config = SettingsConfigDict(
        # read from dotenv format config file
        env_file=".env",
        env_file_encoding="utf-8",
        # ignore extra attributes
        extra="ignore",
    )