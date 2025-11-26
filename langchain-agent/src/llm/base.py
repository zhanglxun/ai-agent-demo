"""
LLM提供商基类模块
定义了所有LLM提供商的基础接口和通用功能
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from langchain_core.language_models.chat_models import BaseChatModel

from ..utils.logger import LoggerMixin
from ..utils.exceptions import LLMProviderError


class BaseLLMProvider(ABC, LoggerMixin):
    """
    LLM提供商基类

    所有LLM提供商都应该继承这个基类，它提供了：
    1. 统一的LLM接口
    2. 内置的日志功能
    3. 性能监控
    4. 错误处理
    5. 配置验证
    """

    def __init__(self, config):
        """初始化LLM提供商"""
        self.config = config
        self.provider_name = getattr(config, 'default_provider', 'unknown')

    @abstractmethod
    def create_llm(self) -> BaseChatModel:
        """
        创建LLM实例

        Returns:
            BaseChatModel: LLM实例
        """
        pass

    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        """
        获取提供商信息

        Returns:
            Dict[str, Any]: 提供商信息
        """
        pass

    def validate_config(self) -> bool:
        """
        验证配置

        Returns:
            bool: 配置是否有效
        """
        try:
            # 基础验证
            return hasattr(self.config, 'default_provider') and self.config.default_provider
        except Exception:
            self.log_error(f"配置验证失败")
            return False

    def get_supported_models(self) -> list:
        """
        获取支持的模型列表

        Returns:
            list: 支持的模型列表
        """
        return []

    def estimate_tokens(self, text: str) -> int:
        """
        估算文本的token数量

        Args:
            text: 输入文本

        Returns:
            int: 估算的token数
        """
        # 简单的估算：大约4个字符=1个token
        return max(1, len(text) // 4)

    def format_error_message(self, error: Exception) -> str:
        """
        格式化错误消息

        Args:
            error: 错误异常

        Returns:
            str: 格式化的错误消息
        """
        return f"[{self.provider_name} LLM错误] {str(error)}"