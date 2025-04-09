# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： extract_setting.py
    @date：2025/4/3 星期四 14:26 
    @desc:
"""
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ExtractSetting(BaseModel):
    """
    Model class for provider response.
    """

    datasource_type: str
    upload_file_key: str
    upload_file_user_id: str
    document_model: Optional[str] = None
    model_config = ConfigDict(arbitrary_types_allowed=True)

    def __init__(self, **data) -> None:
        super().__init__(**data)