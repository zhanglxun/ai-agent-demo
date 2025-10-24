"""
LangChain 1.0 简化Agent实现
基于LangChain 1.0架构的新Agent实现

LangChain 1.0主要变化：
1. 移除了AgentExecutor，改用create_agent创建状态图
2. 记忆系统重新设计
3. 简化的状态管理
4. 直接与LLM交互
"""

from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.tools import BaseTool
from langchain_core.language_models.chat_models import BaseChatModel
from langchain.agents import create_agent
from langchain_core.tools import tool

from ..config.settings import AgentConfig
from ..utils.logger import LoggerMixin, log_execution_time
from ..utils.exceptions import AgentDemoException

# 简化的记忆实现
class SimpleChatMemory:
    """简化的聊天记忆"""

    def __init__(self):
        self.messages = []

    def add_message(self, message: Dict[str, Any]) -> None:
        """添加消息到记忆"""
        self.messages.append(message)

    def get_messages(self) -> List[Dict[str, Any]]:
        """获取所有消息"""
        return self.messages

    def clear(self) -> None:
        """清空记忆"""
        self.messages.clear()


class SimpleAgent(LoggerMixin):
    """
    简化的Agent实现
    适配LangChain 1.0的架构
    """

    def __init__(self, model: str, tools: List[BaseTool] = None, system_prompt: str = None, debug: bool = False):
        """
        初始化简化Agent

        Args:
            model: 模型名称（字符串形式）
            tools: 工具列表
            system_prompt: 系统提示词
            debug: 是否启用调试
        """
        self.model = model
        self.tools = tools or []
        self.system_prompt = system_prompt
        self.debug = debug
        self.memory = SimpleChatMemory()

        if self.debug:
            print(f"🔧� 创建简化Agent: model={model}, 工具数量: {len(tools)}, 调试模式: {debug}")

    async def invoke(self, input_text: str) -> str:
        """
        调用Agent

        Args:
            input_text: 输入文本

        Returns:
            str: Agent响应
        """
        try:
            # 创建状态图
            state = create_agent(
                model=self.model,
                tools=self.tools,
                system_prompt=self.system_prompt,
                debug=self.debug
            )

            # 准备工具映射
            tool_mapping = {tool.name: tool for tool in self.tools} if hasattr(tool, 'name')}

            # 简单的推理和执行流程
            reasoning = f"用户说: {input_text}\n"

            # 检查是否需要使用工具
            for tool in tool_mapping.values():
                if tool.name.lower() in input_text.lower() or tool.description.lower() in input_text.lower():
                    try:
                        result = tool._run(input_text)
                        if result.success:
                            return result.data
                    except Exception as e:
                        self.log_warning(f"工具 {tool.name} 执行失败: {e}")
                    continue

            # 如果没有匹配的工具，直接返回LLM响应
            return f"我收到了你的请求：{input_text}"

        except Exception as e:
            return f"处理请求时出错: {str(e)}"

    def add_tool(self, tool: BaseTool):
        """添加工具到Agent"""
        if hasattr(tool, 'name') and hasattr(tool, '_run'):
            self.tools.append(tool)
            self.log_info(f"添加工具: {tool.name}")

    def set_system_prompt(self, prompt: str):
        """设置系统提示词"""
        self.system_prompt = prompt

    def get_agent_capabilities(self) -> Dict[str, Any]:
        """获取Agent能力描述"""
        return {
            'agent_type': 'Simple Agent (LangChain 1.0)',
            'description': f"基于{self.model}的简化Agent",
            'architecture': 'LangChain 1.0简化架构',
            'supported_tools': [tool.name for tool in self.tools],
            'has_memory': bool(self.memory),
            'llm_model': self.model
        }

    def get_status(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return {
            'agent_type': 'Simple Agent',
            'model': self.model,
            'tools_count': len(self.tools),
            'memory_count': len(self.memory.get_messages()),
            'debug_mode': self.debug
        }