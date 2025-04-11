# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model_entities.py
    @date：2025/3/26 星期三 10:36 
    @desc:
"""
from enum import Enum
from typing import Optional, List, Any
from pydantic import ConfigDict, BaseModel


class ModelType(Enum):
    """
    Enum class for model type.
    """
    LLM = 'LLM'
    EMBEDDING = 'EMBEDDING'
    STT = 'STT'
    TTS = 'TTS'
    IMAGE = 'IMAGE'
    TTI = 'TTI'
    RERANKER = 'RERANKER'

class ModelPropertyKey(Enum):
    """
    Enum class for model property key.
    """
    # (LLMMode) 模式 (模型类型 llm 可用)
    MODE = "mode"
    #  (int) 上下文大小 (模型类型 llm text-embedding 可用)
    CONTEXT_SIZE = "context_size"
    # (int) 最大分块数量 (模型类型 text-embedding moderation 可用)
    MAX_CHUNKS = "max_chunks"
    # (int) 文件最大上传限制，单位：MB。（模型类型 speech2text 可用）
    FILE_UPLOAD_LIMIT = "file_upload_limit"
    #  (string) 支持文件扩展格式，如：mp3,mp4（模型类型 speech2text 可用）
    SUPPORTED_FILE_EXTENSIONS = "supported_file_extensions"
    #  (int) 每块最大字符数 (模型类型 moderation 可用)
    MAX_CHARACTERS_PER_CHUNK = "max_characters_per_chunk"
    #  (string) 缺省音色，必选：alloy,echo,fable,onyx,nova,shimmer（模型类型 tts 可用）
    DEFAULT_VOICE = "default_voice"
    # voices (list) 可选音色列表。
    #    mode (string) 音色模型。（模型类型 tts 可用）
    #    name (string) 音色模型显示名称。（模型类型 tts 可用）
    #    language (string) 音色模型支持语言。（模型类型 tts 可用）
    VOICES = "voices"
    # (int) 单次转换字数限制，默认按段落分段（模型类型 tts 可用）
    WORD_LIMIT = "word_limit"
    # (string) 支持音频文件扩展格式，如：mp3,wav（模型类型 tts 可用）
    AUDIO_TYPE = "audio_type"
    # (int) 支持文字音频转换并发任务数（模型类型 tts 可用）
    MAX_WORKERS = "max_workers"

class ProviderModel(BaseModel):
    """
    Model class for provider model.
    """
    name: str
    desc: str
    model_type: ModelType
    model_properties: dict[ModelPropertyKey, Any] = {}
    model_config = ConfigDict(protected_namespaces=(), extra='allow', use_enum_values=True)

    def __init__(self, **data: dict):
        super().__init__(**data)

class ModelEntity(ProviderModel):
    """
    Model class for AI model.
    """
    parameter_rules: Optional[List[Any]] = []
    model_config = ConfigDict(protected_namespaces=())

    def __init__(self, **data: dict):
        super().__init__(**data)

class ProviderModelParams(BaseModel):
    """
    Model class for provider model parameters.
    """
