# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： __init__.py.py
    @date：2025/3/22 星期六 15:16 
    @desc:
"""
import datetime
from typing import Optional
from pydantic import PositiveInt, Field
from pydantic_settings import BaseSettings

class LoggingConfig(BaseSettings):
    """
    Configuration for application logging
    """

    LOG_LEVEL: str = Field(
        description="Logging level, default to INFO. Set to ERROR for production environments.",
        default="INFO",
    )

    LOG_DIR: Optional[str] = Field(
        description="Dir path for log output.",
        default=None,
    )

    LOG_FILE_MAX_SIZE: PositiveInt = Field(
        description="Maximum file size for file rotation retention, the unit is megabytes (MB)",
        default=20,
    )

    LOG_FILE_BACKUP_COUNT: PositiveInt = Field(
        description="Maximum file backup count file rotation retention",
        default=5,
    )

    LOG_FORMAT: str = Field(
        description="Format string for log messages",
        default="%(asctime)s.%(msecs)03d %(levelname)s [%(threadName)s] [%(filename)s:%(lineno)d] - %(message)s",
    )

    LOG_DATEFORMAT: Optional[str] = Field(
        description="Date format string for log timestamps",
        default=None,
    )

class CeleryBeatConfig(BaseSettings):
    CELERY_BEAT_SCHEDULER_TIME: int = Field(
        description="Interval in days for Celery Beat scheduler execution, default to 1 day",
        default=1,
    )

class CacheConfig(BaseSettings):
    CACHE_DIR: Optional[str] = Field(
        description="Directory path for cache data",
        default=None,
    )
    CACHE_BACKEND: Optional[str] = Field(
        description="Cache backend",
        default="core.web.cache.FileCache",
    )
    CACHE_TIMEOUT: Optional[PositiveInt] = Field(
        description="Cache timeout",
        default=60 * 30
    )

class MailConfig(BaseSettings):
    """
    Configuration for email services
    """

    MAIL_DEFAULT_SEND_FROM: Optional[str] = Field(
        description="Default email address to use as the sender",
        default=None,
    )

    SMTP_SERVER: Optional[str] = Field(
        description="SMTP server hostname",
        default=None,
    )

    SMTP_PORT: Optional[int] = Field(
        description="SMTP server port number",
        default=465,
    )

    SMTP_USERNAME: Optional[str] = Field(
        description="Username for SMTP authentication",
        default=None,
    )

    SMTP_PASSWORD: Optional[str] = Field(
        description="Password for SMTP authentication",
        default=None,
    )

    SMTP_USE_TLS: bool = Field(
        description="Enable TLS encryption for SMTP connections",
        default=False,
    )

    SMTP_USE_SSL: bool = Field(
        description="Enable SSL encryption for SMTP connections",
        default=False,
    )

class AuthConfig(BaseSettings):
    AUTH_HANDLES: Optional[list[str]] = Field(
        description="List of authentication handles",
        default=[
            'core.auth.handle.impl.user_token.UserToken',
            'core.auth.handle.impl.public_access_token.PublicAccessToken',
            'core.auth.handle.impl.application_key.ApplicationKey'
        ],
    )
    JWT_EXPIRATION_DELTA: Optional[datetime.timedelta] = Field(
        description="JWT expiration delta",
        default=datetime.timedelta(seconds=60 * 60 * 2),
    )

class FeatureConfig(
    AuthConfig,
    CacheConfig,
    CeleryBeatConfig,
    LoggingConfig,
    MailConfig
):
    pass