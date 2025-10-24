"""
LangChain AI Agent Demo
一个基于LangChain框架的模块化AI Agent实现，旨在学习LangChain的核心概念和最佳实践。

这个包提供了完整的AI Agent实现，包括：
- 模块化的工具系统
- 可扩展的Agent架构
- 灵活的记忆管理
- 多LLM提供商支持
- 详细的文档和示例

主要模块：
- config: 配置管理
- tools: 工具系统
- agents: Agent实现
- memory: 记忆管理
- llm: LLM提供商
- utils: 工具函数
"""

__version__ = "1.0.0"
__author__ = "AI Agent Demo Team"
__description__ = "基于LangChain的模块化AI Agent实现"

# 导出核心类，方便外部使用
from .config.settings import AgentConfig
from .agents.base import BaseAgent
from .tools.base import BaseCustomTool
from .memory.base import BaseMemory

__all__ = [
    "AgentConfig",
    "BaseAgent",
    "BaseCustomTool",
    "BaseMemory",
]