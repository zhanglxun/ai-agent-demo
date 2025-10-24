"""
工具系统模块
提供丰富的工具集，支持数学计算、时间查询、文本处理、网络搜索等功能

工具系统的设计原则：
1. 模块化：每个工具都是独立的模块
2. 可扩展：易于添加新工具
3. 统一接口：所有工具都遵循相同的接口规范
4. 错误处理：完善的错误处理机制
5. 性能监控：支持工具执行时间监控
"""

from .base import BaseCustomTool, ToolResult, ToolError
from .calculator import CalculatorTool
from .datetime import DateTimeTool
from .text_processor import TextProcessorTool
from .web_search import WebSearchTool
from .weather import WeatherTool

# 工具注册表
TOOL_REGISTRY = {
    "calculator": CalculatorTool,
    "datetime": DateTimeTool,
    "text_processor": TextProcessorTool,
    "web_search": WebSearchTool,
    "weather": WeatherTool,
}

def get_all_tools():
    """获取所有可用工具类"""
    return TOOL_REGISTRY.copy()

def get_tool_class(tool_name: str):
    """根据工具名称获取工具类"""
    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"未知工具: {tool_name}，可用工具: {list(TOOL_REGISTRY.keys())}")
    return TOOL_REGISTRY[tool_name]

def create_tool(tool_name: str, **kwargs):
    """创建工具实例"""
    tool_class = get_tool_class(tool_name)
    return tool_class(**kwargs)

def create_tools_from_config(config):
    """根据配置创建工具列表"""
    tools = []
    for tool_name in config.get_enabled_tools():
        try:
            tool = create_tool(tool_name, config=config)
            tools.append(tool)
        except Exception as e:
            logger = __import__('src.utils.logger', fromlist=['get_logger']).get_logger(__name__)
            logger.warning(f"创建工具 {tool_name} 失败: {e}")

    return tools

__all__ = [
    "BaseCustomTool",
    "ToolResult",
    "ToolError",
    "CalculatorTool",
    "DateTimeTool",
    "TextProcessorTool",
    "WebSearchTool",
    "WeatherTool",
    "TOOL_REGISTRY",
    "get_all_tools",
    "get_tool_class",
    "create_tool",
    "create_tools_from_config",
]