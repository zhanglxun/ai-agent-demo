"""
Agent系统模块
提供各种类型的LangChain Agent实现

Agent系统包括：
1. 基础Agent类 - 所有Agent的基类
2. Zero Shot Agent - 基于描述的简单Agent
3. ReAct Agent - 结合推理和行动的Agent
4. 自定义Agent - 可扩展的Agent框架

主要特性：
- 模块化设计
- 易于扩展
- 完善的错误处理
- 详细的日志记录
- 性能监控
"""

# 尝试导入基类
try:
    from .base_v2 import BaseAgent
except ImportError:
    try:
        from .base import BaseAgent
    except ImportError:
        BaseAgent = object

# 导入Agent实现
from .react_agent import ReActAgent
from .zero_shot_agent import ZeroShotAgent
from .simple_agent import SimpleAgent

# Agent注册表
AGENT_REGISTRY = {
    "simple": SimpleAgent,
    "zero_shot": ZeroShotAgent,
    "react": ReActAgent
}

def get_all_agents():
    """获取所有可用Agent类"""
    return AGENT_REGISTRY.copy()

def get_agent_class(agent_type: str):
    """根据Agent类型获取Agent类"""
    if agent_type not in AGENT_REGISTRY:
        raise ValueError(f"未知Agent类型: {agent_type}，可用类型: {list(AGENT_REGISTRY.keys())}")
    return AGENT_REGISTRY[agent_type]

def create_agent(agent_type: str, config, tools=None, **kwargs):
    """创建Agent实例"""
    agent_class = get_agent_class(agent_type)
    return agent_class(config=config, tools=tools, **kwargs)

__all__ = [
    "BaseAgent",
    "ReActAgent",
    "ZeroShotAgent",
    "AGENT_REGISTRY",
    "get_all_agents",
    "get_agent_class",
    "create_agent",
]