"""
Simple Agent模块
简化版Agent实现，作为其他Agent的基础
"""

from typing import List, Optional, Dict, Any
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.tools import BaseTool

from .base import BaseAgent
from ..config.settings import AgentConfig
from ..utils.exceptions import AgentDemoException


class SimpleAgent(BaseAgent):
    """
    Simple Agent实现

    这是一个基础的Agent实现，提供最基本的功能
    作为其他Agent的基础类
    """

    def __init__(self, config: AgentConfig, tools: Optional[List[BaseTool]] = None, **kwargs):
        """
        初始化Simple Agent

        Args:
            config: Agent配置
            tools: 工具列表
            **kwargs: 其他参数
        """
        self.llm = self._create_llm(config)
        super().__init__(config=config, tools=tools, **kwargs)

    def _create_llm(self, config: AgentConfig) -> BaseChatModel:
        """
        创建LLM实例

        Args:
            config: Agent配置

        Returns:
            BaseChatModel: LLM实例
        """
        from ..llm import create_llm_provider

        try:
            llm = create_llm_provider(config.llm)
            self.log_info(f"LLM创建成功: {config.llm.default_provider}")
            return llm
        except Exception as e:
            raise AgentDemoException(f"LLM创建失败: {str(e)}")

    def run(self, input_text: str) -> str:
        """
        运行Simple Agent

        Args:
            input_text: 用户输入

        Returns:
            str: Agent回复
        """
        try:
            self.log_info(f"Simple Agent处理输入: {input_text}")

            # 构建简单的prompt
            prompt = self._build_simple_prompt(input_text)

            # 直接使用LLM
            response = self.llm.invoke(prompt)

            # 提取回复内容
            result = response.content if hasattr(response, 'content') else str(response)

            self.log_info(f"Simple Agent处理完成")
            return result

        except Exception as e:
            error_msg = f"Simple Agent执行失败: {str(e)}"
            self.log_error(error_msg)
            return error_msg

    def _build_simple_prompt(self, input_text: str) -> str:
        """
        构建简单的prompt

        Args:
            input_text: 用户输入

        Returns:
            str: 构建的prompt
        """
        tools_info = []
        if self.tools:
            for tool in self.tools:
                tools_info.append(f"- {tool.name}: {tool.description}")

        tools_str = "\n".join(tools_info) if tools_info else "无可用工具"

        prompt = f"""你是一个智能助手。

你可以使用以下工具：
{tools_str}

请回答用户的问题：{input_text}

请直接、准确地回答问题。如果需要使用工具，请在回答中说明。
"""

        return prompt

    def get_agent_info(self) -> Dict[str, Any]:
        """获取Agent信息"""
        return {
            'name': 'Simple Agent',
            'type': 'simple',
            'description': '简化版Agent，提供基本的对话功能',
            'tools_count': len(self.tools) if self.tools else 0,
            'memory_type': 'none',
            'max_iterations': 1,
            'verbose': self.config.verbose if hasattr(self, 'config') else True,
            'llm_provider': self.config.llm.default_provider if hasattr(self, 'config') else 'unknown'
        }

    def get_tools_info(self) -> List[Dict[str, str]]:
        """获取工具信息"""
        if not self.tools:
            return []

        return [
            {
                'name': tool.name,
                'description': tool.description
            }
            for tool in self.tools
        ]

    def get_state(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return {
            'agent_name': 'Simple Agent',
            'agent_type': 'simple',
            'execution_state': {
                'is_running': False,
                'last_result': None
            },
            'tools_count': len(self.tools) if self.tools else 0,
            'memory_type': 'none'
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
        self.log_info("Simple Agent记忆清空（无记忆系统）")

    def reset_agent(self):
        """重置Agent"""
        self.log_info("Simple Agent已重置")

    def get_memory_content(self) -> Dict[str, Any]:
        """获取记忆内容"""
        return {'memory_type': None}