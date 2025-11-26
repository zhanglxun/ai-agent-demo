"""
OpenAI LLM提供商实现
"""

from typing import Any, Dict
from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel

from .base import BaseLLMProvider
from ..utils.exceptions import LLMProviderError


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI LLM提供商实现

    支持所有OpenAI的GPT模型
    """

    def create_llm(self) -> BaseChatModel:
        """
        创建OpenAI LLM实例

        Returns:
            BaseChatModel: OpenAI LLM实例
        """
        try:
            # 获取API密钥
            api_key = getattr(self.config, 'openai_api_key', None)
            if not api_key:
                import os
                api_key = os.getenv('OPENAI_API_KEY')

            if not api_key:
                raise LLMProviderError("OpenAI API密钥未配置")

            # 创建ChatOpenAI实例
            llm = ChatOpenAI(
                api_key=api_key,
                model=getattr(self.config, 'openai_model', 'gpt-3.5-turbo'),
                temperature=getattr(self.config, 'openai_temperature', 0.7),
                max_tokens=getattr(self.config, 'openai_max_tokens', 1000),
                timeout=getattr(self.config, 'openai_timeout', 60)
            )

            self.log_info(f"OpenAI LLM创建成功: model={getattr(self.config, 'openai_model', 'gpt-3.5-turbo')}")
            return llm

        except Exception as e:
            error_msg = f"OpenAI LLM创建失败: {str(e)}"
            self.log_error(error_msg)
            raise LLMProviderError(error_msg)

    def get_provider_info(self) -> Dict[str, Any]:
        """
        获取提供商信息

        Returns:
            Dict[str, Any]: 提供商信息
        """
        return {
            'provider_name': 'OpenAI',
            'provider_type': 'cloud',
            'description': 'OpenAI GPT系列语言模型',
            'supported_models': [
                'gpt-3.5-turbo',
                'gpt-4',
                'gpt-4-turbo',
                'gpt-3.5-turbo-16k'
            ],
            'current_model': getattr(self.config, 'openai_model', 'gpt-3.5-turbo'),
            'api_base': 'https://api.openai.com/v1',
            'capabilities': [
                'text_generation',
                'code_generation',
                'function_calling',
                'vision'
            ],
            'pricing_model': 'pay-per-token',
            'rate_limits': {
                'requests_per_minute': 3500,
                'tokens_per_minute': 90000,
                'tokens_per_day': 1000000
            }
        }

    def get_supported_models(self) -> list:
        """
        获取支持的模型列表

        Returns:
            list: 支持的模型列表
        """
        return [
            'gpt-3.5-turbo',
            'gpt-4',
            'gpt-4-turbo',
            'gpt-3.5-turbo-16k',
            'gpt-4-32k'
        ]

    def validate_config(self) -> bool:
        """
        验证OpenAI配置

        Returns:
            bool: 配置是否有效
        """
        if not super().validate_config():
            return False

        # 检查必需的配置项
        required_fields = ['openai_api_key', 'openai_model']
        for field in required_fields:
            if not hasattr(self.config, field) or not getattr(self.config, field):
                self.log_error(f"缺少必需的OpenAI配置: {field}")
                return False

        return True