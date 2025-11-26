"""
Zero Shot Agent模块
实现基于描述的简单Agent

Zero Shot Agent特点：
1. 无需训练即可使用
2. 基于工具描述进行决策
3. 适合简单任务
4. 响应速度快
5. 易于理解和调试

使用场景：
- 简单的工具调用任务
- 快速原型开发
- 教学和演示
- 轻量级应用
"""

from typing import List, Optional, Dict, Any
from abc import abstractmethod
# 尝试导入新版LangChain agent创建函数
try:
    from langchain.agents import create_agent
except ImportError:
    try:
        from langchain.agents.agent import create_agent
    except ImportError:
        # 如果都无法导入，创建简化版Agent
        create_agent = None
# LangChain 1.0 中记忆系统发生了重大变化，暂时使用简单实现
# from langchain.memory import ConversationBufferMemory
from langchain_core.tools import BaseTool
from langchain_core.language_models.chat_models import BaseChatModel

# 尝试导入基类
try:
    from .base_v2 import BaseAgent
except ImportError:
    try:
        from .base import BaseAgent
    except ImportError:
        BaseAgent = object

# 尝试导入配置模块
try:
    from ..config.settings import AgentConfig
    from ..utils.exceptions import AgentDemoException
except ImportError:
    AgentConfig = object
    AgentDemoException = Exception


class ZeroShotAgent(BaseAgent):
    """
    Zero Shot Agent实现

    基于LangChain的ZERO_SHOT_REACT_DESCRIPTION Agent类型，
    无需训练即可使用，通过工具描述理解并调用工具。

    特点：
    - 零样本学习
    - 基于描述推理
    - 简单直接
    - 高效执行
    """

    def __init__(self, config: AgentConfig, tools: Optional[List[BaseTool]] = None, **kwargs):
        """
        初始化Zero Shot Agent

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

    def _create_agent_executor(self):
        """
        创建Zero Shot Agent执行器

        Returns:
            Agent执行器实例
        """
        try:
            # 使用LangChain 1.0的create_agent API
            agent = create_agent(
                model=self.config.llm.default_provider,
                tools=self.tools,
                system_prompt=f"你是一个名为{self.config.agent_name}的智能助手，{self.config.agent_description}。请根据用户的请求使用合适的工具来帮助他们。",
                debug=self.config.verbose
            )

            self.log_info(f"Zero Shot Agent创建成功，工具数量: {len(self.tools)}")
            return agent

        except Exception as e:
            raise AgentDemoException(f"Zero Shot Agent创建失败: {str(e)}")

    def _create_memory(self, config: AgentConfig):
        """
        创建记忆系统

        Args:
            config: Agent配置

        Returns:
            记忆系统实例
        """
        from ..memory import create_memory_system

        try:
            memory = create_memory_system(config)
            self.log_info(f"记忆系统创建成功: {config.memory.memory_type}")
            return memory
        except Exception as e:
            self.log_warning(f"记忆系统创建失败，使用默认记忆: {e}")
            # 使用简单的缓冲记忆作为后备
            from ..memory.simple_buffer_memory import SimpleBufferMemory
            return SimpleBufferMemory(
                memory_key="chat_history",
                max_messages=config.max_message_limit,
                return_messages=True,
                max_token_limit=config.memory.max_token_limit
            )

    def get_agent_capabilities(self) -> Dict[str, Any]:
        """
        获取Agent能力描述

        Returns:
            Dict[str, Any]: 能力描述
        """
        return {
            'agent_type': 'Zero Shot Agent',
            'description': '基于描述的零样本智能代理，无需训练即可使用',
            'strengths': [
                '无需训练数据',
                '基于工具描述进行推理',
                '执行速度快',
                '简单易用',
                '适合原型开发'
            ],
            'limitations': [
                '复杂任务处理能力有限',
                '依赖工具描述质量',
                '缺乏长期记忆',
                '推理深度较浅'
            ],
            'ideal_use_cases': [
                '简单工具调用',
                '信息查询',
                '基础计算任务',
                '快速原型验证',
                '教学演示'
            ],
            'supported_tools': [tool.name for tool in self.tools],
            'llm_provider': self.config.llm.default_provider,
            'memory_type': self.config.memory.memory_type
        }

    def get_usage_examples(self) -> List[Dict[str, str]]:
        """
        获取使用示例

        Returns:
            List[Dict[str, str]]: 使用示例列表
        """
        examples = []

        # 根据可用工具生成示例
        tool_names = [tool.name for tool in self.tools]

        if 'calculator' in tool_names:
            examples.append({
                'input': '计算 123 * 456 + 789',
                'expected_behavior': '调用计算器工具进行数学运算'
            })

        if 'datetime' in tool_names:
            examples.append({
                'input': '现在几点了？明天是几月几号？',
                'expected_behavior': '调用日期时间工具获取当前时间和日期信息'
            })

        if 'web_search' in tool_names:
            examples.append({
                'input': '搜索 Python LangChain 教程',
                'expected_behavior': '调用网络搜索工具查找相关教程'
            })

        if 'text_processor' in tool_names:
            examples.append({
                'input': '统计这段文字的字数：Hello World! 你好世界！',
                'expected_behavior': '调用文本处理工具统计字符和词数'
            })

        if 'weather' in tool_names:
            examples.append({
                'input': '查询北京今天的天气情况',
                'expected_behavior': '调用天气工具获取北京天气信息'
            })

        # 通用示例
        examples.extend([
            {
                'input': '你好，请介绍一下自己',
                'expected_behavior': '直接回答，无需调用工具'
            },
            {
                'input': '帮我计算一下这个月的预算：房租3000，吃饭1500，交通500',
                'expected_behavior': '调用计算器工具进行预算计算'
            }
        ])

        return examples

    def _create_simplified_agent(self):
        """
        创建简化版Zero Shot Agent

        Returns:
            简化版Agent实例
        """
        try:
            # 创建一个简化的Agent包装器
            from .simple_agent import SimpleAgent
            return SimpleAgent(
                config=self.config,
                tools=self.tools
            )
        except Exception as e:
            raise AgentDemoException(f"简化版Zero Shot Agent创建失败: {str(e)}")

    def _create_agent_graph(self):
        """创建Agent图 - 默认实现"""
        # Zero Shot Agent 不需要复杂的Agent图
        # 直接返回None，表示使用简单的工具调用机制
        return None

    def get_prompt_template_info(self) -> Dict[str, Any]:
        """
        获取提示词模板信息

        Returns:
            Dict[str, Any]: 提示词模板信息
        """
        return {
            'template_type': 'ZERO_SHOT_REACT_DESCRIPTION',
            'description': '零样本推理-行动-观察循环模板',
            'structure': [
                '1. 分析用户问题',
                '2. 确定需要的工具',
                '3. 选择并调用工具',
                '4. 观察工具结果',
                '5. 基于结果回答用户'
            ],
            'key_components': {
                'tool_descriptions': '工具名称和描述列表',
                'thought_process': 'Thought: 推理思考过程',
                'action_selection': 'Action: 选择要执行的动作',
                'action_input': 'Action Input: 动作输入参数',
                'observation': 'Observation: 观察执行结果',
                'final_answer': 'Final Answer: 最终答案'
            },
            'advantages': [
                '结构化思考过程',
                '清晰的推理链',
                '易于调试和理解',
                '支持复杂任务分解'
            ]
        }

    def optimize_for_task(self, task_description: str) -> Dict[str, Any]:
        """
        根据任务描述优化Agent配置

        Args:
            task_description: 任务描述

        Returns:
            Dict[str, Any]: 优化建议
        """
        optimization_suggestions = {
            'task_description': task_description,
            'analysis': {},
            'recommendations': []
        }

        # 分析任务类型
        task_lower = task_description.lower()

        if any(word in task_lower for word in ['计算', '数学', '运算']):
            optimization_suggestions['analysis']['task_type'] = 'calculation'
            optimization_suggestions['recommendations'].append({
                'category': '工具配置',
                'suggestion': '确保计算器工具已启用',
                'reason': '计算任务需要数学计算能力'
            })
            optimization_suggestions['recommendations'].append({
                'category': '参数调优',
                'suggestion': '增加max_iterations到20-30',
                'reason': '复杂计算可能需要多次工具调用'
            })

        elif any(word in task_lower for word in ['搜索', '查找', '信息']):
            optimization_suggestions['analysis']['task_type'] = 'information_retrieval'
            optimization_suggestions['recommendations'].append({
                'category': '工具配置',
                'suggestion': '确保网络搜索工具已启用',
                'reason': '信息检索需要搜索能力'
            })

        elif any(word in task_lower for word in ['时间', '日期', '日程']):
            optimization_suggestions['analysis']['task_type'] = 'datetime'
            optimization_suggestions['recommendations'].append({
                'category': '工具配置',
                'suggestion': '确保日期时间工具已启用',
                'reason': '时间相关任务需要日期时间处理能力'
            })

        elif any(word in task_lower for word in ['文本', '分析', '处理']):
            optimization_suggestions['analysis']['task_type'] = 'text_processing'
            optimization_suggestions['recommendations'].append({
                'category': '工具配置',
                'suggestion': '确保文本处理工具已启用',
                'reason': '文本处理需要专门的工具支持'
            })

        else:
            optimization_suggestions['analysis']['task_type'] = 'general'
            optimization_suggestions['recommendations'].append({
                'category': '通用配置',
                'suggestion': '使用默认配置即可',
                'reason': '通用任务不需要特殊优化'
            })

        # 通用优化建议
        if 'complex' in task_lower or '复杂' in task_lower:
            optimization_suggestions['recommendations'].append({
                'category': '记忆配置',
                'suggestion': '增加记忆容量到3000-5000 tokens',
                'reason': '复杂任务需要更多上下文信息'
            })

        if 'debug' in task_lower or '调试' in task_lower:
            optimization_suggestions['recommendations'].append({
                'category': '日志配置',
                'suggestion': '启用verbose模式以获取详细执行过程',
                'reason': '调试需要详细的执行信息'
            })

        return optimization_suggestions

    def get_debug_info(self) -> Dict[str, Any]:
        """
        获取调试信息

        Returns:
            Dict[str, Any]: 调试信息
        """
        return {
            'agent_type': 'Zero Shot Agent',
            'configuration': {
                'max_iterations': self.config.max_iterations,
                'verbose': self.config.verbose,
                'handle_parsing_errors': self.config.handle_parsing_errors,
                'early_stopping_method': self.config.early_stopping_method,
                'save_intermediate_steps': self.config.save_intermediate_steps
            },
            'tools': {
                'count': len(self.tools),
                'names': [tool.name for tool in self.tools],
                'descriptions': {tool.name: tool.description for tool in self.tools}
            },
            'memory': {
                'type': type(self.memory).__name__ if self.memory else None,
                'buffer_size': getattr(self.memory, 'buffer_size', None) if self.memory else None,
                'memory_key': getattr(self.memory, 'memory_key', None) if self.memory else None
            },
            'llm': {
                'provider': self.config.llm.default_provider,
                'model': getattr(self.config.llm, f'{self.config.llm.default_provider}_model', 'unknown'),
                'temperature': getattr(self.config.llm, f'{self.config.llm.default_provider}_temperature', 0.7)
            },
            'execution_state': self.state.to_dict(),
            'performance_stats': self.get_performance_stats()
        }