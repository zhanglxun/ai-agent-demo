"""
自定义异常类
定义了项目中使用的各种异常类型，提供更精确的错误处理
"""

class AgentDemoException(Exception):
    """
    Agent Demo基础异常类

    所有项目特定异常的基类，提供统一的异常处理接口
    """

    def __init__(self, message: str, error_code: str = None, details: dict = None):
        """
        初始化异常

        Args:
            message: 错误消息
            error_code: 错误代码，用于程序化处理
            details: 额外的错误详情
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}

    def __str__(self) -> str:
        """返回格式化的错误信息"""
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message

    def to_dict(self) -> dict:
        """将异常转换为字典格式"""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "details": self.details
        }


class ConfigurationError(AgentDemoException):
    """
    配置错误异常

    当配置文件缺失、格式错误或配置值无效时抛出
    """

    def __init__(self, message: str, config_key: str = None, **kwargs):
        super().__init__(message, error_code="CONFIG_ERROR", **kwargs)
        self.config_key = config_key


class ToolExecutionError(AgentDemoException):
    """
    工具执行错误异常

    当工具执行过程中发生错误时抛出
    """

    def __init__(self, message: str, tool_name: str = None, input_data: str = None, **kwargs):
        super().__init__(message, error_code="TOOL_ERROR", **kwargs)
        self.tool_name = tool_name
        self.input_data = input_data


class LLMError(AgentDemoException):
    """
    LLM相关错误异常

    当LLM调用失败或返回无效结果时抛出
    """

    def __init__(self, message: str, provider: str = None, model: str = None, **kwargs):
        super().__init__(message, error_code="LLM_ERROR", **kwargs)
        self.provider = provider
        self.model = model


class MemoryError(AgentDemoException):
    """
    记忆系统错误异常

    当记忆存储或检索失败时抛出
    """

    def __init__(self, message: str, memory_type: str = None, **kwargs):
        super().__init__(message, error_code="MEMORY_ERROR", **kwargs)
        self.memory_type = memory_type


class ValidationError(AgentDemoException):
    """
    数据验证错误异常

    当输入数据不符合预期格式时抛出
    """

    def __init__(self, message: str, field_name: str = None, expected_type: str = None, **kwargs):
        super().__init__(message, error_code="VALIDATION_ERROR", **kwargs)
        self.field_name = field_name
        self.expected_type = expected_type


class NetworkError(AgentDemoException):
    """
    网络相关错误异常

    当网络请求失败时抛出
    """

    def __init__(self, message: str, url: str = None, status_code: int = None, **kwargs):
        super().__init__(message, error_code="NETWORK_ERROR", **kwargs)
        self.url = url
        self.status_code = status_code