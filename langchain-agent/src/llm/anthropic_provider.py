"""
Anthropic LLM提供商实现
"""

from typing import Any, Dict
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models.chat_models import BaseChatModel

from .base import BaseLLMProvider
from ..utils.exceptions import LLMProviderError


class AnthropicProvider(BaseLLMProvider):
    """
    Anthropic LLM提供商实现

    支持所有Anthropic的Claude模型
    """

    def create_llm(self) -> BaseChatModel:
        """
        创建Anthropic LLM实例

        Returns:
            BaseChatModel: Anthropic LLM实例
        """
        try:
            # 获取API密钥
            api_key = getattr(self.config, 'anthropic_api_key', None)
            if not api_key:
                import os
                api_key = os.getenv('ANTHROPIC_API_KEY')

            if not api_key:
                raise LLMProviderError("Anthropic API密钥未配置")

            # 创建ChatAnthropic实例
            llm = ChatAnthropic(
                api_key=api_key,
                model=getattr(self.config, 'anthropic_model', 'claude-3-haiku-20240307'),
                temperature=getattr(self.config, 'anthropic_temperature', 0.7),
                max_tokens=getattr(self.config, 'anthropic_max_tokens', 1000),
                timeout=getattr(self.config, 'anthropic_timeout', 60)
            )

            self.log_info(f"Anthropic LLM创建成功: model={getattr(self.config, 'anthropic_model', 'claude-3-haiku-20240307')}")
            return llm

        except Exception as e:
            error_msg = f"Anthropic LLM创建失败: {str(e)}"
            self.log_error(error_msg)
            raise LLMProviderError(error_msg)

    def get_provider_info(self) -> Dict[str, Any]:
        """
        获取提供商信息

        Returns:
            Dict[str, Any]: 提供商信息
        """
        return {
            'provider_name': 'Anthropic',
            'provider_type': 'cloud',
            'description': 'Anthropic Claude系列语言模型',
            'supported_models': [
                'claude-3-haiku-20240307',
                'claude-3-sonnet-20240229',
                'claude-3-opus-20240229'
            ],
            'current_model': getattr(self.config, 'anthropic_model', 'claude-3-haiku-20240307'),
            'api_base': 'https://api.anthropic.com',
            'capabilities': [
                'text_generation',
                'code_generation',
                'analysis',
                'vision'
            ],
            'pricing_model': 'pay-per-token',
            'rate_limits': {
                'requests_per_minute': 1000,
                'tokens_per_minute': 40000,
                'context_window': 200000
            },
            'features': [
                'constitutional_ai',
                'long_context',
                'tool_use'
            ]
        }

    def get_supported_models(self) -> list:
        """
        获取支持的模型列表

        Returns:
            list: 支持的模型列表
        """
        return [
            'claude-3-haiku-20240307',
            'claude-3-sonnet-20240229',
            'claude-3-opus-20240229'
        ]

    def validate_config(self) -> bool:
        """
        验证Anthropic配置

        Returns:
            bool: 配置是否有效
        """
        if not super().validate_config():
            return False

        # 检查必需的配置项
        required_fields = ['anthropic_api_key', 'anthropic_model']
        for field in required_fields:
            if not hasattr(self.config, field) or not getattr(self.config, field):
                self.log_error(f"缺少必需的Anthropic配置: {field}")
                return False

        return True