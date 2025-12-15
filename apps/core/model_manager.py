# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： model_manager.py
    @date：2025/4/4 星期五 17:04 
    @desc:
"""
import json
from typing import Dict, Any, Optional, List, Sequence, cast, Union, Iterator

from django.db.models import Q, QuerySet
from django.utils.translation import gettext as _
from langchain_core.documents import Document
from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import BaseMessage, BaseMessageChunk
from langchain_core.runnables import RunnableConfig
from django.db import connection

from core.exception.exceptions import EkbApiException
from core.models_provider.__base.large_language_model import LargeLanguageModel
from core.models_provider.__base.rerank_model import RerankModel
from core.models_provider.__base.speech2text_model import Speech2TextModel
from core.models_provider.__base.text_embedding_model import TextEmbeddingModel
from core.models_provider.__base.tti_model import TTIModel
from core.models_provider.__base.tts_model import TTSModel
from core.models_provider.model_manager import EkbModel
from core.models_provider.provider_manager import get_model_instance
from core.utils.rsa_util import rsa_long_decrypt
from setting.models.model import Model

class ModelInstance:
    def __init__(self, provider: str, model: EkbModel, model_type: str, model_name: str, credential: Dict[str, Any]):
        self.provider = provider
        self.model = model
        self.model_name = model_name
        self.model_type = model_type
        self.credential = credential

    def invoke_llm(
            self,
            input: LanguageModelInput,
            config: Optional[RunnableConfig] = None,
            stream: bool = True,
            *,
            stop: Optional[List[str]] = None,
            **kwargs: Any,
    ) -> Union[Iterator[BaseMessageChunk] | BaseMessage]:
        if stream:
            return self.stream(input, config, stop=stop, **kwargs)
        else:
            return self.invoke(input, config, stop=stop, **kwargs)

    def invoke(
            self,
            input: LanguageModelInput,
            config: Optional[RunnableConfig] = None,
            *,
            stop: Optional[List[str]] = None,
            **kwargs: Any,
    ) -> BaseMessage:
        if not isinstance(self.model, LargeLanguageModel):
            raise Exception("Model type instance is not LargeLanguageModel")

        self.model = cast(LargeLanguageModel, self.model)
        return self.model.invoke(input, config, stop=stop, **kwargs)

    def stream(
            self,
            input: LanguageModelInput,
            config: Optional[RunnableConfig] = None,
            *,
            stop: Optional[list[str]] = None,
            **kwargs: Any,
    ) -> Iterator[BaseMessageChunk]:
        if not isinstance(self.model, LargeLanguageModel):
            raise Exception("Model type instance is not LargeLanguageModel")

        self.model = cast(LargeLanguageModel, self.model)
        return self.model.stream(input, config, stop=stop, **kwargs)

    def get_llm_num_tokens_from_messages(self, messages: list[BaseMessage]) -> int:
        if not isinstance(self.model, LargeLanguageModel):
            raise Exception("Model type instance is not LargeLanguageModel")

        self.model = cast(LargeLanguageModel, self.model)
        return self.model.get_num_tokens_from_messages(messages=messages)

    def get_llm_num_tokens(self, text: str) -> int:
        if not isinstance(self.model, LargeLanguageModel):
            raise Exception("Model type instance is not LargeLanguageModel")

        self.model = cast(LargeLanguageModel, self.model)
        return self.model.get_num_tokens(text=text)

    def invoke_text_query(self, text: str) -> list[float]:
        if not isinstance(self.model, TextEmbeddingModel):
            raise Exception("Model type instance is not TextEmbeddingModel")

        self.model = cast(TextEmbeddingModel, self.model)
        return self.model.embed_query(text)

    def invoke_text_embedding(self, texts: list[str]) -> list[list[float]]:
        if not isinstance(self.model, TextEmbeddingModel):
            raise Exception("Model type instance is not TextEmbeddingModel")

        self.model = cast(TextEmbeddingModel, self.model)
        return self.model.embed_documents(texts)

    def get_text_embedding_num_tokens(self, texts: list[str]) -> list[int]:
        if not isinstance(self.model, TextEmbeddingModel):
            raise Exception("Model type instance is not TextEmbeddingModel")

        self.model = cast(TextEmbeddingModel, self.model)
        return self.model.get_text_embedding_num_tokens(texts=texts)

    def invoke_rerank(
        self,
        query: str,
        docs: list[str],
        score_threshold: Optional[float] = None,
        top_n: Optional[int] = None,
    ) -> Sequence[Document]:
        if not isinstance(self.model, RerankModel):
            raise Exception("Model type instance is not RerankModel")

        self.model = cast(RerankModel, self.model)
        return self.model.invoke(query=query, docs=docs, score_threshold=score_threshold, top_n=top_n)

    def invoke_stt(self, audio_file) -> str:
        if not isinstance(self.model, Speech2TextModel):
            raise Exception("Model type instance is not Speech2TextModel")

        self.model = cast(Speech2TextModel, self.model)
        return self.model.speech_to_text(audio_file)

    def invoke_tti(self, prompt: str, negative_prompt: str = None) -> list[str]:
        if not isinstance(self.model, TTIModel):
            raise Exception("Model type instance is not TTIModel")

        self.model = cast(TTIModel, self.model)
        return self.model.generate_image(prompt, negative_prompt)

    def invoke_tts(self, text) -> bytes:
        if not isinstance(self.model, TTSModel):
            raise Exception("Model type instance is not TTSModel")

        self.model = cast(TTSModel, self.model)
        return self.model.text_to_speech(text)

    def get_model_schema(self):
        # TODO 待实现获取模型配置信息
        pass

class ModelManager:

    @staticmethod
    def get_model_by_id(model_id, user_id) -> Optional[Model]:
        model = QuerySet(Model).filter(id=model_id).first()
        # 手动关闭数据库连接
        connection.close()
        if model is None:
            raise EkbApiException(_('Model does not exist'))
        if model.permission_type == 'PRIVATE' and str(model.user_id) != str(user_id):
            raise EkbApiException(_('No permission to use this model') + f"{model.name}")
        return model

    def get_user_model(self, user_id: str) -> list[Model]:
        return list(Model.objects.filter(
            (Q(user_id=user_id) | (Q(permission_type='PUBLIC') & ~Q(user_id=user_id))) &
            Q(status='SUCCESS')))

    def get_model_instance_by_model_user_id(self, model_id: str, user_id: str, **kwargs) -> ModelInstance:
        model = self.get_model_by_id(model_id, user_id)
        model_instance = get_model_instance(model.provider, model.model_type, model.model_name, json.loads(
            rsa_long_decrypt(model.credential)), **kwargs)
        return ModelInstance(provider=model.provider, model_type=model.model_type, model_name=model.name,
                             credential=json.loads(
                                 rsa_long_decrypt(model.credential)), model=model_instance)

    def get_model_instance(self, user_id: str, model_type: str, model_name: str = None, provider: str = None, **kwargs) -> ModelInstance:
        user_model_list =self.get_user_model(user_id)
        if not user_model_list:
            raise EkbApiException(500, _("user does not have a model"))
        if not provider:
            models = [model for model in user_model_list if model.model_type == model_type]
        else:
            models = [model for model in user_model_list if model.model_type == model_type
                  and model.provider == provider and model.model_name == model_name]
        if not models:
            raise EkbApiException(500, _("user does not have a model"))
        model = models[0]
        model_instance = get_model_instance(model.provider, model.model_type, model.model_name, json.loads(
                                                 rsa_long_decrypt(model.credential)), **kwargs)
        return ModelInstance(provider=provider, model_type=model.model_type, model_name=model.name, credential=json.loads(
                                                 rsa_long_decrypt(model.credential)), model=model_instance)