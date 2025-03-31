# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： provider_configuration.py
    @date：2025/3/27 星期四 15:33 
    @desc:
"""
from core.models_provider.entities.model_entities import ModelType
from core.models_provider.entities.provider_entities import Provider
from core.models_provider.model_manager import ModelInstanceFactory
from core.models_provider.provider.azure.config import init_azure_openai
from core.models_provider.provider.azure.embedding import AzureOpenAIEmbeddingModel
from core.models_provider.provider.azure.image import AzureOpenAIImage
from core.models_provider.provider.azure.llm import AzureChatModel
from core.models_provider.provider.azure.stt import AzureOpenAISpeechToTextModel
from core.models_provider.provider.azure.tti import AzureOpenAITextToImageModel
from core.models_provider.provider.azure.tts import AzureOpenAITextToSpeechModel
from core.models_provider.provider.ollama.config import init_ollama_openai
from core.models_provider.provider.ollama.embedding import OllamaEmbeddingModel
from core.models_provider.provider.ollama.image import OllamaImageModel
from core.models_provider.provider.ollama.llm import OllamaChatModel
from core.models_provider.provider.ollama.reranker import OllamaRerankerModel
from core.models_provider.provider.xinference.config import init_xinference_openai
from core.models_provider.provider.xinference.embedding import XinferenceEmbeddingModel
from core.models_provider.provider.xinference.image import XinferenceImageModel
from core.models_provider.provider.xinference.llm import XinferenceChatModel
from core.models_provider.provider.xinference.stt import XInferenceSpeechToTextModel
from core.models_provider.provider.xinference.tti import XinferenceTextToImageModel
from core.models_provider.provider.xinference.tts import XInferenceTextToSpeechModel


class ProviderConfiguration:
    provider_map: dict[str, Provider]

    def __init__(self):
        self.provider_map = {}

    def init_app(self):
        # azure_openai_provider
        azure_openai_provider = init_azure_openai()
        self.provider_map[azure_openai_provider.provider] = azure_openai_provider
        ModelInstanceFactory.register_model_instance(azure_openai_provider.provider, ModelType.LLM, AzureChatModel)
        ModelInstanceFactory.register_model_instance(azure_openai_provider.provider, ModelType.EMBEDDING, AzureOpenAIEmbeddingModel)
        ModelInstanceFactory.register_model_instance(azure_openai_provider.provider, ModelType.IMAGE, AzureOpenAIImage)
        ModelInstanceFactory.register_model_instance(azure_openai_provider.provider, ModelType.STT, AzureOpenAISpeechToTextModel)
        ModelInstanceFactory.register_model_instance(azure_openai_provider.provider, ModelType.TTI, AzureOpenAITextToImageModel)
        ModelInstanceFactory.register_model_instance(azure_openai_provider.provider, ModelType.TTS, AzureOpenAITextToSpeechModel)

        # ollama_openai_provider
        ollama_openai_provider = init_ollama_openai()
        self.provider_map[ollama_openai_provider.provider] = ollama_openai_provider
        ModelInstanceFactory.register_model_instance(ollama_openai_provider.provider, ModelType.LLM, OllamaChatModel)
        ModelInstanceFactory.register_model_instance(ollama_openai_provider.provider, ModelType.EMBEDDING, OllamaEmbeddingModel)
        ModelInstanceFactory.register_model_instance(ollama_openai_provider.provider, ModelType.IMAGE, OllamaImageModel)
        ModelInstanceFactory.register_model_instance(ollama_openai_provider.provider, ModelType.RERANKER, OllamaRerankerModel)

        # xinference_openai_provider
        xinference_openai_provider = init_xinference_openai()
        self.provider_map[xinference_openai_provider.provider] = xinference_openai_provider
        ModelInstanceFactory.register_model_instance(xinference_openai_provider.provider, ModelType.LLM, XinferenceChatModel)
        ModelInstanceFactory.register_model_instance(xinference_openai_provider.provider, ModelType.EMBEDDING, XinferenceEmbeddingModel)
        ModelInstanceFactory.register_model_instance(xinference_openai_provider.provider, ModelType.IMAGE, XinferenceImageModel)
        ModelInstanceFactory.register_model_instance(xinference_openai_provider.provider, ModelType.STT, XInferenceSpeechToTextModel)
        ModelInstanceFactory.register_model_instance(xinference_openai_provider.provider, ModelType.TTI, XinferenceTextToImageModel)
        ModelInstanceFactory.register_model_instance(xinference_openai_provider.provider, ModelType.TTS, XInferenceTextToSpeechModel)