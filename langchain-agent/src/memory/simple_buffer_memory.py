"""
简单的缓冲记忆实现
为LangChain 1.0提供基础的记忆功能
"""

from typing import List, Dict, Any, Optional
from datetime import datetime

from ..utils.logger import LoggerMixin


class SimpleBufferMemory(LoggerMixin):
    """
    简单的对话缓冲记忆实现

    LangChain 1.0中记忆系统发生了重大变化，
    这个类提供了基础的对话历史管理功能
    """

    def __init__(self,
                 memory_key: str = "chat_history",
                 max_messages: int = 50,
                 return_messages: bool = True,
                 max_token_limit: int = 2000):
        """
        初始化简单缓冲记忆

        Args:
            memory_key: 记忆键名
            max_messages: 最大消息数量
            return_messages: 是否返回消息对象
            max_token_limit: 最大token限制
        """
        self.memory_key = memory_key
        self.max_messages = max_messages
        self.return_messages = return_messages
        self.max_token_limit = max_token_limit

        # 存储消息
        self.messages: List[Dict[str, Any]] = []

        # 统计信息
        self.total_tokens = 0

        self.log_info(f"简单缓冲记忆初始化完成: max_messages={max_messages}, max_tokens={max_token_limit}")

    def add_message(self, message: Dict[str, Any]) -> None:
        """
        添加消息到记忆中

        Args:
            message: 消息字典
        """
        self.messages.append(message)

        # 简单的token计数（估算）
        message_text = message.get('content', '')
        estimated_tokens = len(message_text.split()) * 1.3  # 粗略估算
        self.total_tokens += estimated_tokens

        # 检查是否需要清理
        if len(self.messages) > self.max_messages:
            # 移除最旧的消息
            removed_message = self.messages.pop(0)
            removed_tokens = len(removed_message.get('content', '').split()) * 1.3
            self.total_tokens -= removed_tokens
            self.log_debug(f"移除旧消息，当前消息数: {len(self.messages)}")

        # 如果超过token限制，也进行清理
        while self.total_tokens > self.max_token_limit and len(self.messages) > 1:
            removed_message = self.messages.pop(0)
            removed_tokens = len(removed_message.get('content', '').split()) * 1.3
            self.total_tokens -= removed_tokens

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        加载记忆变量

        Args:
            inputs: 输入变量

        Returns:
            Dict[str, Any]: 包含记忆的变量
        """
        return {self.memory_key: self.messages if self.return_messages else str(self.messages)}

    def save_context(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        保存上下文

        Args:
            inputs: 输入变量

        Returns:
            Dict[str, Any]: 保存后的变量
        """
        # 对于简单记忆，保存上下文和加载变量是相同的
        return self.load_memory_variables(inputs)

    def clear(self) -> None:
        """清空记忆"""
        self.messages.clear()
        self.total_tokens = 0
        self.log_info("记忆已清空")

    def get_message_count(self) -> int:
        """获取消息数量"""
        return len(self.messages)

    def get_token_count(self) -> int:
        """获取token数量估算"""
        return self.total_tokens

    def get_last_message(self) -> Optional[Dict[str, Any]]:
        """获取最后一条消息"""
        return self.messages[-1] if self.messages else None

    def get_messages_by_type(self, message_type: str) -> List[Dict[str, Any]]:
        """
        根据类型获取消息

        Args:
            message_type: 消息类型（如 'human', 'ai'）

        Returns:
            List[Dict[str, Any]]: 匹配的消息列表
        """
        return [msg for msg in self.messages if msg.get('type') == message_type]

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "memory_key": self.memory_key,
            "max_messages": self.max_messages,
            "return_messages": self.return_messages,
            "max_token_limit": self.max_token_limit,
            "current_messages": len(self.messages),
            "current_tokens": self.total_tokens,
            "messages": self.messages
        }