"""
记忆系统模块
提供各种类型的记忆管理实现

LangChain 1.0版本发生了重大变化，本模块提供：
1. 简单缓冲记忆 - 基础的对话历史管理
2. 向量记忆 - 基于向量相似度的长期记忆
3. 自定义记忆基类 - 用于扩展的记忆系统

主要特性：
- 简化的API设计
- 可扩展的架构
- 兼容性支持
- 性能优化
"""

from .base import BaseMemory
from .simple_buffer_memory import SimpleBufferMemory

# 记忆注册表 - 更新为1.0兼容版本
MEMORY_REGISTRY = {
    "buffer": SimpleBufferMemory,
    "simple": SimpleBufferMemory,
}

# 对于复杂记忆类型，暂时标记为不可用
UNAVAILABLE_MEMORIES = [
    "vector", "custom", "combined"
]

def get_all_memories():
    """获取所有可用记忆类型"""
    available = {k: v for k, v in MEMORY_REGISTRY.items()}
    print(f"注意：LangChain 1.0中以下记忆类型暂时不可用: {UNAVAILABLE_MEMORIES}")
    return available

def get_memory_class(memory_type: str):
    """根据记忆类型获取记忆类"""
    if memory_type in UNAVAILABLE_MEMORIES:
        raise ValueError(
            f"记忆类型 '{memory_type}' 在LangChain 1.0中暂时不可用。"
            f"可用类型: {list(MEMORY_REGISTRY.keys())}。"
            f"建议使用 'buffer' 或 'simple' 类型。"
        )

    if memory_type not in MEMORY_REGISTRY:
        raise ValueError(f"未知记忆类型: {memory_type}，可用类型: {list(MEMORY_REGISTRY.keys())}")

    return MEMORY_REGISTRY[memory_type]

def create_memory_system(config):
    """
    创建记忆系统实例

    Args:
        config: 记忆配置对象

    Returns:
        记忆系统实例
    """
    memory_type = config.memory_type

    # 如果请求的记忆类型不可用，使用buffer作为后备
    if memory_type in UNAVAILABLE_MEMORIES:
        from ..utils.logger import get_logger
        logger = get_logger(__name__)
        logger.warning(f"记忆类型 '{memory_type}' 在LangChain 1.0中不可用，使用 'buffer' 代替")
        memory_type = "buffer"
        config.memory_type = memory_type

    memory_class = get_memory_class(memory_type)
    return memory_class(config)

__all__ = [
    "BaseMemory",
    "SimpleBufferMemory",
    "MEMORY_REGISTRY",
    "UNAVAILABLE_MEMORIES",
    "get_all_memories",
    "get_memory_class",
    "create_memory_system",
]