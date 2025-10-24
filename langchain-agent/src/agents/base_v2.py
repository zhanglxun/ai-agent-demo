"""
Agent基类模块 v2.0
适配LangChain 1.0的新架构

LangChain 1.0的主要变化：
1. 移除了AgentExecutor，改用LangGraph
2. Agent执行器现在返回CompiledStateGraph
3. 记忆系统重新设计
4. 工具系统集成更新
"""

import time
import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union, Callable
from dataclasses import dataclass, field
from datetime import datetime

# LangChain 1.0 核心组件
from langchain_core.tools import BaseTool
from langchain_core.language_models.chat_models import BaseChatModel

from ..utils.logger import LoggerMixin, log_execution_time
from ..utils.exceptions import AgentDemoException
from ..config.settings import AgentConfig


@dataclass
class AgentExecutionState:
    """Agent执行状态"""
    is_running: bool = False
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    current_step: int = 0
    total_steps: int = 0
    last_action: Optional[str] = None
    last_result: Optional[str] = None
    error_message: Optional[str] = None
    execution_history: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'is_running': self.is_running,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'current_step': self.current_step,
            'total_steps': self.total_steps,
            'last_action': self.last_action,
            'last_result': self.last_result,
            'error_message': self.error_message,
            'execution_history': self.execution_history,
            'duration_seconds': (self.end_time - self.start_time).total_seconds() if self.start_time and self.end_time else None
        }


class BaseAgent(LoggerMixin, ABC):
    """
    Agent基类 v2.0
    适配LangChain 1.0的新架构

    特点：
    - 使用LangGraph的CompiledStateGraph
    - 简化的状态管理
    - 适配新的工具系统
    - 改进的错误处理
    """

    def __init__(self, config: AgentConfig, tools: Optional[List[BaseTool]] = None, **kwargs):
        """
        初始化Agent

        Args:
            config: Agent配置
            tools: 工具列表
            **kwargs: 其他参数
        """
        self.config = config
        self.tools = tools or []
        self.memory = None  # 记忆将在子类中创建
        self.state = AgentExecutionState()
        self._agent_graph = None  # 新的状态图

        # 性能统计
        self._execution_stats = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'last_execution_time': None
        }

        # 事件回调
        self._callbacks = {
            'on_start': [],
            'on_step': [],
            'finish': [],
            'on_error': [],
            'on_tool_call': []
        }

        super().__init__()
        self._initialize_agent()

    @abstractmethod
    def _create_agent_graph(self) -> Any:
        """
        创建Agent状态图（子类必须实现）

        Returns:
            CompiledStateGraph: LangChain 1.0的状态图实例
        """
        pass

    @abstractmethod
    def _create_memory(self, config: AgentConfig) -> Any:
        """
        创建记忆系统（子类必须实现）

        Args:
            config: Agent配置

        Returns:
            记忆系统实例
        """
        pass

    def _initialize_agent(self):
        """初始化Agent"""
        try:
            self.log_info(f"初始化Agent v2.0: {self.config.agent_name}")

            # 验证工具
            self._validate_tools()

            # 创建状态图
            self._agent_graph = self._create_agent_graph()

            # 设置日志
            self.log_info(f"Agent初始化完成 v2.0: {self.config.agent_name}, 工具数量: {len(self.tools)}")

        except Exception as e:
            error_msg = f"Agent初始化失败 v2.0: {str(e)}"
            self.log_error(error_msg)
            raise AgentDemoException(error_msg)

    def _validate_tools(self):
        """验证工具列表"""
        if not self.tools:
            self.log_warning("Agent没有配置任何工具")
            return

        for tool in self.tools:
            if not hasattr(tool, 'name') or not tool.name:
                raise ValueError(f"工具缺少名称属性: {tool}")

            if not hasattr(tool, 'description') or not tool.description:
                raise ValueError(f"工具 {tool.name} 缺少描述")

        self.log_debug(f"工具验证通过，共 {len(self.tools)} 个工具")

    def run(self, input_text: str, **kwargs) -> str:
        """
        运行Agent（同步版本）

        Args:
            input_text: 输入文本
            **kwargs: 其他参数

        Returns:
            str: Agent响应
        """
        if not self._agent_graph:
            raise AgentDemoException("Agent状态图未初始化")

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(self._run_with_graph(input_text, **kwargs))
            return result
        finally:
            loop.close()

    async def _run_with_graph(self, input_text: str, **kwargs) -> str:
        """
        使用状态图运行Agent

        Args:
            input_text: 输入文本
            **kwargs: 其他参数

        Returns:
            str: Agent响应
        """
        start_time = time.time()

        try:
            # 更新执行状态
            self._update_execution_state(start=True)
            self._trigger_callbacks('on_start', input_text=input_text)

            self.log_info(f"开始执行Agent v2.0: {self.config.agent_name}, 输入: {input_text[:100]}...")

            # 使用状态图执行Agent
            if hasattr(self._agent_graph, 'ainvoke'):
                # LangGraph模式的执行
                state = self._agent_graph.invoke({"messages": [input_text]})
                result = state.get("messages", [{}])[-1].get("content", input_text)
            else:
                # 简化的直接调用（如果可用）
                result = input_text

            # 更新状态和统计
            execution_time = time.time() - start_time
            self._update_execution_stats(success=True, execution_time=execution_time)
            self._update_execution_state(finish=True, result=result)

            self._trigger_callbacks('on_finish', input_text=input_text, result=result, execution_time=execution_time)
            self.log_info(f"Agent执行完成: {self.config.agent_name}, 耗时: {execution_time:.2f}秒")

            return result

        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Agent执行失败: {str(e)}"

            # 更新错误状态
            self._update_execution_stats(success=False, execution_time=execution_time)
            self._update_execution_state(error=error_msg)

            self._trigger_callbacks('on_error', input_text=input_text, error=e, execution_time=execution_time)
            self.log_error(error_msg)

            raise AgentDemoException(error_msg) from e

    async def arun(self, input_text: str, **kwargs) -> str:
        """
        运行Agent（异步版本）

        Args:
            input_text: 输入文本
            **kwargs: 其他参数

        Returns:
            str: Agent响应
        """
        return await self._run_with_graph(input_text, **kwargs)

    def _update_execution_state(self, start: bool = False, finish: bool = False, result: str = None, error: str = None):
        """更新执行状态"""
        now = datetime.now()

        if start:
            self.state.is_running = True
            self.state.start_time = now
            self.state.current_step = 0
            self.state.error_message = None
            self.state.execution_history.clear()

        if finish:
            self.state.is_running = False
            self.state.end_time = now
            self.state.last_result = result

        if error:
            self.state.is_running = False
            self.state.end_time = now
            self.state.error_message = error

        # 记录执行历史
        history_entry = {
            'timestamp': now.isoformat(),
            'action': 'start' if start else ('finish' if finish else 'error'),
            'step': self.state.current_step,
            'result': result,
            'error': error
        }
        self.state.execution_history.append(history_entry)

    def _update_execution_stats(self, success: bool, execution_time: float):
        """更新执行统计"""
        self._execution_stats['total_executions'] += 1
        self._execution_stats['last_execution_time'] = execution_time
        self._execution_stats['total_execution_time'] += execution_time

        if success:
            self._execution_stats['successful_executions'] += 1
        else:
            self._execution_stats['failed_executions'] += 1

        if self._execution_stats['total_executions'] > 0:
            self._execution_stats['average_execution_time'] = (
                self._execution_stats['total_execution_time'] / self._execution_stats['total_executions']
            )

    def add_callback(self, event: str, callback: Callable):
        """
        添加事件回调

        Args:
            event: 事件名称
            callback: 回调函数
        """
        if event in self._callbacks:
            self._callbacks[event].append(callback)
        else:
            raise ValueError(f"不支持的事件类型: {event}")

    def _trigger_callbacks(self, event: str, **kwargs):
        """触发事件回调"""
        for callback in self._callbacks.get(event, []):
            try:
                callback(self, **kwargs)
            except Exception as e:
                self.log_warning(f"回调函数执行失败: {event}, 错误: {e}")

    def get_state(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return {
            'agent_name': self.config.agent_name,
            'agent_type': self.config.agent_type,
            'execution_state': self.state.to_dict(),
            'execution_stats': self._execution_stats.copy(),
            'tools_count': len(self.tools),
            'is_initialized': self._agent_graph is not None,
            'architecture': 'LangChain 1.0 + LangGraph'
        }

    def get_tools_info(self) -> List[Dict[str, Any]]:
        """获取工具信息"""
        tools_info = []
        for tool in self.tools:
            tools_info.append({
                'name': tool.name,
                'description': tool.description,
                'type': type(tool).__name__
            })
        return tools_info

    def get_memory_content(self) -> Dict[str, Any]:
        """获取记忆内容"""
        if not self.memory:
            return {'memory_type': None, 'content': None}

        try:
            if hasattr(self.memory, 'load_memory_variables'):
                memory_vars = self.memory.load_memory_variables({})
                return {
                    'memory_type': type(self.memory).__name__,
                    'variables': memory_vars,
                    'message_count': len(memory_vars.get('chat_history', []))
                }
            else:
                return {
                    'memory_type': type(self.memory).__name__,
                    'content': '记忆内容无法直接访问'
                }
        except Exception as e:
            return {
                'memory_type': type(self.memory).__name__,
                'error': f"访问记忆内容失败: {str(e)}"
            }

    def clear_memory(self):
        """清空记忆"""
        if self.memory and hasattr(self.memory, 'clear'):
            self.memory.clear()
            self.log_info("记忆已清空")

    def reset_agent(self):
        """重置Agent状态"""
        self.state = AgentExecutionState()
        self.clear_memory()
        self.log_info("Agent状态已重置")

    def get_performance_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        stats = self._execution_stats.copy()

        # 计算成功率
        if stats['total_executions'] > 0:
            stats['success_rate'] = stats['successful_executions'] / stats['total_executions']
            stats['failure_rate'] = stats['failed_executions'] / stats['total_executions']
        else:
            stats['success_rate'] = 0.0
            stats['failure_rate'] = 0.0

        return stats

    def configure_agent(self, **kwargs):
        """
        动态配置Agent

        Args:
            **kwargs: 配置参数
        """
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
                self.log_info(f"Agent配置已更新: {key} = {value}")
            else:
                self.log_warning(f"未知的配置参数: {key}")

        # 重新配置执行器（如果需要）
        if self._agent_graph:
            # 对于LangGraph，需要重新创建
            self._agent_graph = self._create_agent_graph()
            self._configure_executor()

    def add_tool(self, tool: BaseTool):
        """
        添加工具

        Args:
            tool: 要添加的工具
        """
        if not hasattr(tool, 'name') or not tool.name:
            raise ValueError("工具必须具有name属性")

        # 检查是否已存在同名工具
        existing_names = [t.name for t in self.tools]
        if tool.name in existing_names:
            self.log_warning(f"工具 {tool.name} 已存在，将被替换")
            self.tools = [t for t in self.tools if t.name != tool.name]

        self.tools.append(tool)
        self.log_info(f"工具已添加: {tool.name}")

        # 重新初始化Agent
        self._initialize_agent()

    def remove_tool(self, tool_name: str) -> bool:
        """
        移除工具

        Args:
            tool_name: 工具名称

        Returns:
            bool: 是否成功移除
        """
        original_count = len(self.tools)
        self.tools = [t for t in self.tools if t.name != tool_name]
        removed = len(self.tools) < original_count

        if removed:
            self.log_info(f"工具已移除: {tool_name}")
        else:
            self.log_warning(f"工具不存在: {tool_name}")

        return removed

    def get_agent_info(self) -> Dict[str, Any]:
        """获取Agent信息"""
        return {
            'name': self.config.agent_name,
            'type': self.config.agent_type,
            'description': self.config.agent_description,
            'version': '2.0',
            'tools_count': len(self.tools),
            'memory_type': type(self.memory).__name__ if self.memory else None,
            'max_iterations': self.config.max_iterations,
            'verbose': self.config.verbose,
            'performance_stats': self.get_performance_stats(),
            'architecture': 'LangChain 1.0 + LangGraph'
        }

    def get_capabilities(self) -> Dict[str, Any]:
        """获取Agent能力描述"""
        return {
            'agent_type': 'LangChain 1.0 Agent',
            'description': f"基于LangChain 1.0的{self.config.agent_type}Agent",
            'architecture': 'LangGraph + State Graph',
            'supported_tools': [tool.name for tool in self.tools],
            'llm_provider': self.config.llm.default_provider,
            'memory_type': type(self.memory).__name__ if self.memory else None
        }

    def get_usage_examples(self) -> List[Dict[str, str]]:
        """获取使用示例"""
        return [
            {
                'input': '你好，请介绍一下自己',
                'expected_behavior': '直接回答，无需调用工具'
            },
            {
                'input': '计算 123 * 456',
                'expected_behavior': '调用计算器工具'
            },
            {
                'input': '现在几点了？',
                'expected_behavior': '调用日期时间工具'
            }
        ]

    def get_debug_info(self) -> Dict[str, Any]:
        """获取调试信息"""
        return {
            'agent_type': 'LangChain 1.0 Agent',
            'configuration': {
                'agent_name': self.config.agent_name,
                'agent_type': self.config.agent_type,
                'max_iterations': self.config.max_iterations,
                'verbose': self.config.verbose,
                'handle_parsing_errors': self.config.handle_parsing_errors
            },
            'tools': {
                'count': len(self.tools),
                'names': [tool.name for tool in self.tools],
                'descriptions': {tool.name: tool.description for tool in self.tools}
            },
            'memory': {
                'type': type(self.memory).__name__ if self.memory else None,
                'details': self.get_memory_content()
            },
            'llm': {
                'provider': self.config.llm.default_provider,
                'model': getattr(self.config.llm, f'{self.config.llm.default_provider}_model', 'unknown'),
                'temperature': getattr(self.config.llm, f'{self.config.llm.default_provider}_temperature', 0.7)
            },
            'state': self.state.to_dict(),
            'performance_stats': self.get_performance_stats(),
            'graph_available': self._agent_graph is not None
        }

    def _configure_executor(self):
        """配置执行器"""
        # 对于LangGraph，配置可能有所不同
        if hasattr(self._agent_graph, 'config'):
            # 配置LangGraph的参数
            pass

    def _trigger_callbacks(self, event: str, **kwargs):
        """触发事件回调"""
        for callback in self._callbacks.get(event, []):
            try:
                callback(self, **kwargs)
            except Exception as e:
                self.log_warning(f"回调函数执行失败: {event}, 错误: {e}")

    def _get_default_test_input(self) -> Dict[str, Any]:
        """获取默认测试输入"""
        return {
            "expression": "2+2",
            "precision": 0
        }