# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： config.py
    @date：2025/3/30 星期日 22:58 
    @desc:
"""
import os

from configs import PROJECT_DIR
from core.models_provider.entities.model_entities import ModelType, ModelEntity
from core.models_provider.entities.provider_entities import Provider
from core.models_provider.entities.schema_entities import SliderField, TooltipLabel, TooltipAttr, SliderAttr, \
    TextInputField, SecretField
from core.utils.file_util import get_file_content


def init_xinference_openai():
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
    return Provider(
        provider='model_xinference_provider',
        name='Xorbits Inference',
        icon=get_file_content(os.path.join(PROJECT_DIR, "apps", "core", 'models_provider', 'provider', "xinference", "icon",
                                           'xinference_icon_svg')),
        supported_model_types=[ModelType.LLM, ModelType.EMBEDDING, ModelType.IMAGE, ModelType.STT, ModelType.TTI, ModelType.TTS],
        provider_credential_schema=[
            TextInputField(field="api_base", label="API URL", required=True),
            SecretField(field="api_key", label="API Key", required=True),
        ],
        models=[
            # LLM
            ModelEntity(
                name="deepseek",
                desc="Deepseek is a large-scale language model with 13 billion parameters.",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-chat",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-coder",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-coder-instruct",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="deepseek-vl-chat",
                desc="",
                model_type=ModelType.LLM,
                parameter_rules=parameter_rules,
            ),
            # IMAGE
            ModelEntity(
                name="deepseek-vl-chat",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="qwen-vl-chat",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="yi-vl-chat",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="omnilmm",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="internvl-chat",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="cogvlm2",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="MiniCPM-Llama3-V-2_5",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="GLM-4V",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="MiniCPM-V-2.6",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="internvl2",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="qwen2-vl-instruct",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="llama-3.2-vision",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="llama-3.2-vision-instruct",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            ModelEntity(
                name="glm-edge-v",
                desc="",
                model_type=ModelType.IMAGE,
                parameter_rules=parameter_rules,
            ),
            # EMBEDDING
            ModelEntity(
                name="bge-base-zh",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-base-zh-v1.5",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-base-en",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-base-en-v1.5",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-large-zh",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-large-zh-v1.5",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-large-zh-noinstruct",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-large-en",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="bge-large-en-v1.5",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="jina-embeddings-v2-base-en",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="jina-embeddings-v2-base-zh",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="jina-embeddings-v2-small-en",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="m3e-base",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="m3e-large",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="m3e-small",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="text2vec-base-chinese",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="text2vec-base-chinese-paraphrase",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="text2vec-base-chinese-sentence",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="text2vec-base-multilingual",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            ModelEntity(
                name="text2vec-large-chinese",
                desc="",
                model_type=ModelType.EMBEDDING,
            ),
            # STT
            ModelEntity(
                name="Belle-whisper-large-v3-zh",
                desc="",
                model_type=ModelType.STT,
            ),
            # TTI
            ModelEntity(
                name="sd-turbo",
                desc="",
                model_type=ModelType.TTI,
            ),
            ModelEntity(
                name="sdxl-turbo",
                desc="",
                model_type=ModelType.TTI,
            ),
            ModelEntity(
                name="stable-diffusion-v1.5",
                desc="",
                model_type=ModelType.TTI,
            ),
            ModelEntity(
                name="stable-diffusion-xl-base-1.0",
                desc="",
                model_type=ModelType.TTI,
            ),
            ModelEntity(
                name="sd3-medium",
                desc="",
                model_type=ModelType.TTI,
            ),
            ModelEntity(
                name="FLUX.1-schnell",
                desc="",
                model_type=ModelType.TTI,
            ),
            ModelEntity(
                name="FLUX.1-dev",
                desc="",
                model_type=ModelType.TTI,
            ),
            # TTS
            ModelEntity(
                name="CosyVoice-300M-SFT",
                desc="",
                model_type=ModelType.TTS,
            ),
        ]
    )