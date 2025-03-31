# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： schema_entities.py
    @date：2025/3/28 星期五 15:54 
    @desc:
"""
from enum import Enum
from typing import List, Any, Optional, Union
from pydantic import BaseModel

class BaseLabel(BaseModel):
    """
    Base label.
    """
    input_type: str
    label: str

class TooltipAttr(BaseModel):
    """
    Tooltip attribute.
    """
    tooltip: str

class TooltipLabel(BaseLabel):
    """
    TooltipLabel.
    """
    input_type: str = "TooltipLabel"
    attrs: TooltipAttr = None

class FieldType(Enum):
    """
    Enum class for Field type.
    """
    TEXT_INPUT = "TextInput"
    SECRET_INPUT = "PasswordInput"
    SELECT = "SingleSelect"
    RADIO = "Radio"
    SWITCH = "Slider"

class SliderAttr(BaseModel):
    """
    Slider.
    """
    min: Optional[float] = None
    max: Optional[int] = None
    step: Optional[float] = None
    precision: Optional[int] = None

class BaseField(BaseModel):
    """
    BaseField class for credential.
    """
    field: str
    label: Union[str, TooltipLabel]
    required: bool = False
    default_value: Optional[Any] = None
    show_default_value: bool = False

class RadioField(BaseField):
    """
    RadioField class for credential.
    """
    input_type: str = "Radio"
    option_list: List[str] = None

class SelectField(BaseField):
    """
    SelectField class for credential.
    """
    input_type: str = "SingleSelect"
    option_list: List[str] = None

class SliderField(BaseField):
    """
    SliderField class for credential.
    """
    input_type: str = "Slider"
    attrs: SliderAttr = None

class TextInputField(BaseField):
    """
    TextInputField class for credential.
    """
    input_type: str = "TextInput"

class SecretField(BaseField):
    """
    SecretField class for credential.
    """
    input_type: str = "PasswordInput"

