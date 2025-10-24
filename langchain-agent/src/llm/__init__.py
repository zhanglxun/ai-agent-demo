"""
LLM提供商模块
提供多种大语言模型的统一接口

支持的LLM提供商：
1. OpenAI - GPT系列模型
2. Anthropic - Claude系列模型
3. 本地模型 - 支持本地部署的开源模型
4. 自定义LLM - 可扩展的LLM接口

主要特性：
- 统一的LLM接口
- 自动fallback机制
- 性能监控
- 成本追踪
"""

from .base import BaseLLMProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider

# LLM提供商注册表
LLM_REGISTRY = {
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
}

def get_all_providers():
    """获取所有可用LLM提供商"""
    return LLM_REGISTRY.copy()

def get_provider_class(provider_name: str):
    """根据提供商名称获取提供商类"""
    if provider_name not in LLM_REGISTRY:
        raise ValueError(f"未知LLM提供商: {provider_name}，可用提供商: {list(LLM_REGISTRY.keys())}")
    return LLM_REGISTRY[provider_name]

def create_llm_provider(config):
    """创建LLM提供商实例"""
    provider_name = config.default_provider
    provider_class = get_provider_class(provider_name)
    return provider_class(config)

__all__ = [
    "BaseLLMProvider",
    "OpenAIProvider",
    "AnthropicProvider",
    "LLM_REGISTRY",
    "get_all_providers",
    "get_provider_class",
    "create_llm_provider",
]