# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： provider_entities.py
    @date：2025/3/28 星期五 10:12 
    @desc:
"""
from typing import Sequence, Optional, List, Any
from pydantic import BaseModel, Field

from core.models_provider.entities.model_entities import ModelType, ModelEntity
from core.models_provider.entities.schema_entities import TextInputField, SecretField, TooltipLabel, SliderField, \
    SliderAttr, TooltipAttr


class Provider(BaseModel):
    """
    Model class for provider.
    """
    provider: str
    name: str
    icon: str
    supported_model_types: Sequence[ModelType]
    models: list[ModelEntity] = Field(default_factory=list)
    provider_credential_schema: Optional[List[Any]] = None

    class Config:
        use_enum_values = True


if __name__ == '__main__':
    provider: Provider = Provider(
        provider='test',
        name='test',
        icon='icon.png',
        supported_model_types=[ModelType.LLM, ModelType.EMBEDDING],
        provider_credential_schema=[
            TextInputField(field="api_base", label="API URL", required=True),
            SecretField(field="api_key", label="API Key", required=True),
        ],
        models=[
            ModelEntity(
                name="deepseek-r1:32b",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=[
                    SliderField(
                        field="temperature",
                        label=TooltipLabel(label="Temperature", attrs=TooltipAttr(
                            tooltip="Higher values make the output more random, while lower values make it more focused and deterministic")),
                        required=True,
                        default_value=0.3,
                        show_default_value=True,
                        attrs=SliderAttr(min=0.1, max=1, step=0.01, precision=2)
                    ),
                    SliderField(
                        field="max_tokens",
                        label=TooltipLabel(label="Output the maximum Tokens", attrs=TooltipAttr(
                            tooltip="Specify the maximum number of tokens that the model can generate")),
                        required=True,
                        default_value=1024,
                        show_default_value=True,
                        attrs=SliderAttr(min=1, max=100000, step=1, precision=0)
                    ),
                ]
            )
        ]
    )
    print(provider.model_dump_json(exclude_none=True))