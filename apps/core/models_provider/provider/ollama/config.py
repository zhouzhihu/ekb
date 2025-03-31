# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： config.py
    @date：2025/3/30 星期日 14:18 
    @desc:
"""
import os

from configs import PROJECT_DIR
from core.models_provider.entities.model_entities import ModelType, ModelEntity
from core.models_provider.entities.provider_entities import Provider
from core.models_provider.entities.schema_entities import SliderField, TooltipLabel, TooltipAttr, SliderAttr, \
    TextInputField, SecretField
from core.utils.file_util import get_file_content


def init_ollama_openai():
    parameter_rules = [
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
    return Provider(
        provider='model_ollama_provider',
        name='Ollama',
        icon=get_file_content(os.path.join(PROJECT_DIR, "apps", "core", 'models_provider', 'provider', "ollama", "icon", 'ollama_icon_svg')),
        supported_model_types=[ModelType.LLM, ModelType.EMBEDDING, ModelType.IMAGE, ModelType.RERANKER],
        provider_credential_schema=[
            TextInputField(field="api_base", label="API URL", required=True),
            SecretField(field="api_key", label="API Key", required=True),
        ],
        models=[
            # LLM
            ModelEntity(
                name="deepseek-r1:1.5b",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-r1:7b",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-r1:8b",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-r1:14b",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-r1:32b",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            # IMAGE
            ModelEntity(
                name="llava:7b",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="llava:13b",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="llava:34b",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            # EMBEDDING
            ModelEntity(
                name="nomic-embed-text",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            # RERANKER
            ModelEntity(
                name="linux6200/bge-reranker-v2-m3",
                desc="",
                model_type=ModelType.RERANKER,
            ),

        ]
    )