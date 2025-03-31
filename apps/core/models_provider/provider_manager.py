# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： provider_manager.py
    @date：2025/3/26 星期三 10:23 
    @desc:
"""
from typing import Dict, Any, List, cast

from core.models_provider.entities.model_entities import ModelType
from core.models_provider.entities.provider_entities import Provider
from core.models_provider.entities.schema_entities import BaseField
from core.models_provider.model_manager import ModelInstanceFactory
from extensions import ext_provider


def get_model_instance(provider: str, model_type: str, model_name: str, credential: Dict[str, Any], **kwargs):
    """
    获取模型实例
    :param provider: 供应商
    :param model_type: 模型类型
    :param model_name: 模型名称
    :param credential: 模型认证
    :param kwargs: 扩展参数
    :return: 模型实例
    """
    model_instance = ModelInstanceFactory.get_model_instance(provider, model_type)
    if not model_instance:
        raise ValueError(f"{provider} must be registered")
    return model_instance.create(model_name, credential, **kwargs)

def get_model_list(provider: str, model_type: str):
    """
    获取模型列表
    :param provider: 供应商
    :param model_type: 模型类型
    :return: 模型列表
    """
    provider_configuration = ext_provider.provider_configuration
    provider_entities: Provider = provider_configuration.provider_map[provider]
    return [model.model_dump() for model in provider_entities.models if model.model_type == model_type]

def get_model_type_list(provider: str) -> List[dict[str, str]]:
    """
    获取供应商模型类型
    :param provider: 供应商
    :return: 模型类型
    """
    provider_configuration = ext_provider.provider_configuration
    provider_entities: Provider = provider_configuration.provider_map[provider]
    model_types = [ModelType(mt) for mt in provider_entities.supported_model_types]
    return [{'key': model_type.name, 'value': model_type.value} for model_type in model_types]

def get_model_parameter_default_data(provider: str, model_type: str, model_name: str) -> Dict[str, Any]:
    """
    获取模型参数默认值
    :param provider: 供应商
    :param model_type: 模型类型
    :param model_name: 模型名称
    :return: 模型参数默认值
    """
    provider_configuration = ext_provider.provider_configuration
    provider_entities: Provider = provider_configuration.provider_map[provider]
    parameter_rules = [model.parameter_rules for model in provider_entities.models if model.model_type == model_type and model.name == model_name]
    if not parameter_rules:
        return {}
    parameter_rules = cast(List[BaseField], parameter_rules[0])
    return {rule.field: rule.default_value for rule in parameter_rules if hasattr(rule, "default_value") and rule.default_value}

class ProviderManager:
    pass

if __name__ == "__main__":
    from extensions.ext_provider import init_app
    init_app()
    # 模型实例测试
    # try:
    #     model = get_model_instance("model_ollama_provider", "LLM", "deepseek-r1:32b", {"api_base":"http://127.0.0.1:11434/"})
    #     res = model.invoke([HumanMessage(content='你是谁？')])
    #     print(res)
    # except Exception as e:
    #     traceback.print_exc()
    #     if isinstance(e, EkbApiException):
    #         raise e
    #     raise EkbApiException("0000",'Verification failed, please check whether the parameters are correct')
    # 获取模型列表测试
    # print(get_model_list("model_ollama_provider", ModelType.LLM.name))
    # 获取供应商模型列表测试
    # print(get_model_type_list("model_ollama_provider"))
    # 获取模型参数默认值
    # print(get_model_parameter_default_data("model_ollama_provider", "LLM", "deepseek-r1:32b"))



