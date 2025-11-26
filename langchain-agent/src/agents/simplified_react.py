"""
简化版ReAct Agent实现
当标准LangChain导入失败时使用这个实现
"""

from typing import List, Optional, Dict, Any
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import BaseTool
from langchain_core.language_models.chat_models import BaseChatModel

from .base import BaseAgent
from ..config.settings import AgentConfig
from ..utils.exceptions import AgentDemoException


class SimplifiedReActAgent:
    """
    简化版ReAct Agent实现

    当标准LangChain导入失败时的备选方案
    实现基本的推理-行动-观察循环
    """

    def __init__(self, llm: BaseChatModel, tools: List[BaseTool],
                 memory=None, config: AgentConfig = None):
        """
        初始化简化版ReAct Agent

        Args:
            llm: LLM实例
            tools: 工具列表
            memory: 记忆系统
            config: Agent配置
        """
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.memory = memory
        self.config = config or AgentConfig()
        self.max_iterations = self.config.max_iterations
        self.verbose = self.config.verbose

    def run(self, input_text: str) -> str:
        """
        运行简化版ReAct Agent

        Args:
            input_text: 用户输入

        Returns:
            str: Agent回复
        """
        self._log_if_verbose(f"开始处理输入: {input_text}")

        # 构建prompt
        prompt = self._build_react_prompt(input_text)

        try:
            # 使用LLM处理
            response = self.llm.invoke(prompt)
            return response.content
        except Exception as e:
            error_msg = f"Agent执行失败: {str(e)}"
            self._log_if_verbose(error_msg)
            return error_msg

    def _build_react_prompt(self, input_text: str) -> str:
        """
        构建ReAct风格的prompt

        Args:
            input_text: 用户输入

        Returns:
            str: 构建的prompt
        """
        tools_info = []
        for tool in self.tools.values():
            tools_info.append(f"- {tool.name}: {tool.description}")

        tools_str = "\n".join(tools_info)

        prompt = f"""你是一个智能助手，可以使用以下工具：

{tools_str}

请按照ReAct格式回答问题：

1. Thought: 思考如何解决用户的问题
2. Action: 选择并执行一个工具（格式：Action[工具名]: 输入参数）
3. Action Input: 工具的具体输入
4. Observation: 观察工具执行结果
5. 重复步骤1-4直到获得最终答案
6. Thought: 给出最终答案

用户问题：{input_text}

请开始回答："""

        return prompt

    def _log_if_verbose(self, message: str):
        """如果启用详细模式则记录日志"""
        if self.verbose:
            print(f"[ReAct Agent] {message}")

    def get_agent_info(self) -> Dict[str, Any]:
        """获取Agent信息"""
        return {
            'name': 'Simplified ReAct Agent',
            'type': 'react',
            'description': '简化版ReAct Agent，用于标准导入失败时的备选方案',
            'tools_count': len(self.tools),
            'memory_type': 'simple' if self.memory else 'none',
            'max_iterations': self.max_iterations,
            'verbose': self.verbose,
            'llm_provider': self.config.llm.default_provider
        }

    def get_tools_info(self) -> List[Dict[str, str]]:
        """获取工具信息"""
        return [
            {
                'name': name,
                'description': tool.description
            }
            for name, tool in self.tools.items()
        ]

    def get_state(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return {
            'agent_name': 'Simplified ReAct Agent',
            'agent_type': 'react',
            'execution_state': {
                'is_running': False,
                'last_result': None
            },
            'tools_count': len(self.tools),
            'memory_type': 'simple'
        }

    def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        return {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'success_rate': 0.0,
            'failure_rate': 0.0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'last_execution_time': None
        }

    def clear_memory(self):
        """清空记忆"""
        if hasattr(self.memory, 'clear'):
            self.memory.clear()
        self._log_if_verbose("记忆已清空")

    def reset_agent(self):
        """重置Agent"""
        self._log_if_verbose("Agent已重置")

    def get_memory_content(self) -> Dict[str, Any]:
        """获取记忆内容"""
        if not self.memory:
            return {'memory_type': None}

        return {
            'memory_type': 'simple',
            'variables': {}
        }