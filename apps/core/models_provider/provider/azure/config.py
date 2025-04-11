# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： config.py
    @date：2025/3/29 星期六 19:33 
    @desc:
"""
import os

from configs import PROJECT_DIR
from core.models_provider.entities.model_entities import ModelType, ModelEntity
from core.models_provider.entities.provider_entities import Provider
from core.models_provider.entities.schema_entities import TextInputField, SecretField, SliderField, TooltipLabel, \
    SliderAttr, TooltipAttr
from core.utils.file_util import get_file_content


def init_azure_openai() -> Provider:
    parameter_rules = [
        SliderField(
            field="temperature",
            label=TooltipLabel(label="Temperature", attrs=TooltipAttr(
                tooltip="Higher values make the output more random, while lower values make it more focused and deterministic")),
            required=True,
            default_value=0.7,
            show_default_value=True,
            attrs=SliderAttr(min=0.1, max=1, step=0.01, precision=2)
        ),
        SliderField(
            field="max_tokens",
            label=TooltipLabel(label="Output the maximum Tokens", attrs=TooltipAttr(
                tooltip="Specify the maximum number of tokens that the model can generate")),
            required=True,
            default_value=800,
            show_default_value=True,
            attrs=SliderAttr(min=1, max=100000, step=1, precision=0)
        ),
    ]
    o3_mini_parameter_rules = [
        SliderField(
            field="max_completion_tokens",
            label=TooltipLabel(label="Output the maximum Tokens", attrs=TooltipAttr(
                tooltip="Specify the maximum number of tokens that the model can generate")),
            required=True,
            default_value=800,
            show_default_value=True,
            attrs=SliderAttr(min=1, max=5000, step=1, precision=0)
        ),
    ]
    return Provider(
        provider='model_azure_provider',
        name='Azure OpenAI',
        icon=get_file_content(os.path.join(PROJECT_DIR, "apps", "core", 'models_provider', 'provider', "azure", "icon", 'azure_icon_svg')),
        supported_model_types=[ModelType.LLM, ModelType.EMBEDDING, ModelType.IMAGE, ModelType.STT, ModelType.TTI, ModelType.TTS],
        provider_credential_schema=[
            TextInputField(field="api_version", label="Api Version", required=True),
            TextInputField(field="api_base", label="Azure Endpoint", required=True),
            SecretField(field="api_key", label="API Key", required=True),
        ],
        models=[
            # LLM
            ModelEntity(
                name="Azure OpenAI",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
                api_version='2023-05-15'
            ),
            ModelEntity(
                name="gpt-4",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
                api_version='2023-05-15'
            ),
            ModelEntity(
                name="gpt-4o",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
                api_version='2023-05-15'
            ),
            ModelEntity(
                name="gpt-4o-mini",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
                api_version='2023-05-15'
            ),
            # IMAGE
            ModelEntity(
                name="gpt-4o",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
                api_version='2023-05-15'
            ),
            ModelEntity(
                name="gpt-4o-mini",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
                api_version='2023-05-15'
            ),
            # EMBEDDING
            ModelEntity(
                name="text-embedding-3-large",
                desc="",
                model_type=ModelType.EMBEDDING,
                api_version='2023-05-15'
            ),
            ModelEntity(
                name="text-embedding-3-small",
                desc="",
                model_type=ModelType.EMBEDDING,
                api_version='2023-05-15'
            ),
            ModelEntity(
                name="text-embedding-ada-002",
                desc="",
                model_type=ModelType.EMBEDDING,
                api_version='2023-05-15'
            ),
            # STT
            ModelEntity(
                name="whisper",
                desc="",
                model_type=ModelType.STT,
                api_version='2023-05-15'
            ),
            # TTI
            ModelEntity(
                name="dall-e-3",
                desc="",
                model_type=ModelType.TTI,
                api_version='2023-05-15'
            ),
            # TTS
            ModelEntity(
                name="tts",
                desc="",
                model_type=ModelType.TTS,
                api_version='2023-05-15'
            ),
        ]
    )

