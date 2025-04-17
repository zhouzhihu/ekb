# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： llm_generator.py
    @date：2025/4/16 星期三 0:35 
    @desc:
"""
from typing import cast

from langchain_core.messages import SystemMessage, BaseMessage, HumanMessage

from core.llm_generator.prompts import GENERATOR_QA_PROMPT
from core.model_manager import ModelManager
from core.models_provider.entities.model_entities import ModelType


class LLMGenerator:
    @classmethod
    def generate_qa_document(cls, user_id: str, query, document_language: str):
        prompt = GENERATOR_QA_PROMPT.format(language=document_language)

        model_manager = ModelManager()
        model_instance = model_manager.get_model_instance(
            user_id=user_id,
            model_type=ModelType.LLM.name,
        )

        prompt_messages = [SystemMessage(content=prompt), HumanMessage(content=query)]

        response = cast(
            BaseMessage,
            model_instance.invoke_llm(
                input=prompt_messages,
                config={
                    "configurable": {
                        # 降低随机性
                        "temperature": 0.01,
                        # 限制生成长度
                        "max_tokens": 2000,
                    }
                },
                stream=False,
            ),
        )

        answer = cast(str, response.content)
        return answer.strip()