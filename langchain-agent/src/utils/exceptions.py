"""
自定义异常类模块
定义了项目中使用的所有自定义异常类型
"""


class AgentDemoException(Exception):
    """Agent Demo基础异常类"""
    pass


class LLMProviderError(Exception):
    """LLM提供商异常类"""
    pass


class ToolExecutionError(Exception):
    """工具执行异常类"""
    pass


class MemoryError(Exception):
    """记忆系统异常类"""
    pass


class ConfigurationError(Exception):
    """配置错误异常类"""
    pass


class NetworkError(Exception):
    """网络相关错误异常"""
    pass


class AgentInitializationError(Exception):
    """Agent初始化异常类"""
    pass