"""
ReAct Agent模块
实现结合推理和行动的Agent

ReAct (Reasoning and Acting) 特点：
1. 推理-行动-观察循环
2. 更强的推理能力
3. 适合复杂任务
4. 透明的思考过程
5. 更好的错误处理

使用场景：
- 复杂的多步任务
- 需要深度推理的问题
- 决策制定任务
- 问题求解
"""

from typing import List, Optional, Dict, Any
# 尝试新版本导入路径
try:
    from langchain.agents import AgentExecutor, create_react_agent
except ImportError:
    try:
        from langchain.agents.agent import AgentExecutor
        from langchain.agents.react.base import create_react_agent
    except ImportError:
        # 如果都无法导入，使用自定义实现
        AgentExecutor = None
        create_react_agent = None

from langchain_core.prompts import PromptTemplate
# 尝试导入memory模块
try:
    from langchain.memory import ConversationBufferMemory
except ImportError:
    try:
        from langchain_core.memory import ConversationBufferMemory
    except ImportError:
        # 如果都失败，创建简单memory
        ConversationBufferMemory = None
from langchain_core.tools import BaseTool
from langchain_core.language_models.chat_models import BaseChatModel

from .base import BaseAgent
from ..config.settings import AgentConfig
from ..utils.exceptions import AgentDemoException

# 导入简化版本实现
from .simplified_react import SimplifiedReActAgent


class ReActAgent(BaseAgent):
    """
    ReAct Agent实现

    基于LangChain的ReAct (Reasoning and Acting) 框架，
    结合推理和行动，具有更强的复杂任务处理能力。

    特点：
    - 推理-行动-观察循环
    - 结构化思考过程
    - 复杂任务分解
    - 透明决策过程
    - 更好的错误恢复
    """

    def __init__(self, config: AgentConfig, tools: Optional[List[BaseTool]] = None, **kwargs):
        """
        初始化ReAct Agent

        Args:
            config: Agent配置
            tools: 工具列表
            **kwargs: 其他参数
        """
        self.llm = self._create_llm(config)
        self.prompt_template = self._create_prompt_template(config)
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

    def _create_prompt_template(self, config: AgentConfig) -> PromptTemplate:
        """
        创建ReAct提示词模板

        Args:
            config: Agent配置

        Returns:
            PromptTemplate: 提示词模板
        """
        # 尝试从LangChain Hub获取标准ReAct提示词
        try:
            from langchain import hub
            prompt = hub.pull("hwchase17/react")
            self.log_info("使用标准ReAct提示词模板")
            return prompt
        except Exception as e:
            self.log_warning(f"无法获取标准ReAct提示词，使用自定义模板: {e}")
            return self._create_custom_react_prompt(config)

    def _create_custom_react_prompt(self, config: AgentConfig) -> PromptTemplate:
        """
        创建自定义ReAct提示词模板

        Args:
            config: Agent配置

        Returns:
            PromptTemplate: 自定义提示词模板
        """
        template = f"""
你是一个智能助手，名为{config.agent_name}。你的描述是：{config.agent_description}

你可以使用以下工具：
{{tools}}

请按照以下格式进行思考和行动：

Thought: 分析用户的问题，思考需要什么信息以及如何使用工具来获取这些信息

Action: 选择一个工具的名称（必须是上述工具之一）

Action Input: 选择工具所需的输入参数

Observation: 观察工具执行的结果

... (这个思考-行动-观察的过程可以重复多次)

Thought: 我现在知道最终答案了

Final Answer: 基于所有观察结果，给出最终答案

重要提醒：
1. 在Final Answer之前，必须有至少一次Observation
2. 如果工具无法回答问题，尝试使用其他工具
3. 如果所有工具都无法解决问题，在Final Answer中说明原因
4. 对于简单的问候或对话，可以直接给出Final Answer
5. 始终使用中文进行思考和回答

对话历史：
{{chat_history}}

当前问题：
{{input}}

{{agent_scratchpad}}
"""

        return PromptTemplate(
            input_variables=["input", "tools", "tool_names", "agent_scratchpad", "chat_history"],
            template=template
        )

    def _create_agent_executor(self):
        """
        创建ReAct Agent执行器

        Returns:
            AgentExecutor: Agent执行器实例
        """
        # 检查导入是否成功
        if AgentExecutor is None or create_react_agent is None:
            # 如果标准导入失败，创建简化版本
            self.log_warning("LangChain标准导入失败，创建简化版ReAct Agent")
            return self._create_simplified_agent()

        try:
            # 使用LangChain的create_react_agent创建ReAct Agent
            agent = create_react_agent(
                llm=self.llm,
                tools=self.tools,
                prompt=self.prompt_template
            )

            # 创建执行器
            executor = AgentExecutor(
                agent=agent,
                tools=self.tools,
                memory=self.memory,
                verbose=self.config.verbose,
                max_iterations=self.config.max_iterations,
                handle_parsing_errors=self.config.handle_parsing_errors,
                return_intermediate_steps=self.config.save_intermediate_steps
            )

            self.log_info(f"ReAct Agent执行器创建成功，工具数量: {len(self.tools)}")
            return executor

        except Exception as e:
            raise AgentDemoException(f"ReAct Agent执行器创建失败: {str(e)}")

    def _create_memory(self, config: AgentConfig):
        """
        创建记忆系统

        Args:
            config: Agent配置

        Returns:
            BaseMemory: 记忆系统实例
        """
        from ..memory import create_memory_system

        try:
            memory = create_memory_system(config.memory)
            self.log_info(f"记忆系统创建成功: {config.memory.memory_type}")
            return memory
        except Exception as e:
            self.log_warning(f"记忆系统创建失败，使用默认记忆: {e}")
            # 使用简单的对话记忆作为后备
            if ConversationBufferMemory:
                return ConversationBufferMemory(
                    memory_key="chat_history",
                    return_messages=True,
                    max_token_limit=config.memory.max_token_limit
                )
            else:
                # 如果memory导入失败，返回None
                return None

    def get_reasoning_process(self, input_text: str) -> Dict[str, Any]:
        """
        分析推理过程（模拟）

        Args:
            input_text: 输入文本

        Returns:
            Dict[str, Any]: 推理过程分析
        """
        reasoning_steps = []

        # 分析输入文本
        reasoning_steps.append({
            'step': 1,
            'type': 'analysis',
            'description': '分析用户需求和问题类型',
            'content': f"用户问题: {input_text}"
        })

        # 确定所需工具
        required_tools = []
        input_lower = input_text.lower()

        if any(word in input_lower for word in ['计算', '数学', '加减乘除']):
            required_tools.append('calculator')
            reasoning_steps.append({
                'step': 2,
                'type': 'tool_selection',
                'description': '确定需要计算器工具',
                'content': '问题涉及数学计算，需要使用计算器工具'
            })

        if any(word in input_lower for word in ['搜索', '查找', '信息']):
            required_tools.append('web_search')
            reasoning_steps.append({
                'step': 3,
                'type': 'tool_selection',
                'description': '确定需要网络搜索工具',
                'content': '问题需要外部信息，需要使用搜索工具'
            })

        if any(word in input_lower for word in ['时间', '日期', '几点']):
            required_tools.append('datetime')
            reasoning_steps.append({
                'step': 4,
                'type': 'tool_selection',
                'description': '确定需要日期时间工具',
                'content': '问题涉及时间信息，需要使用日期时间工具'
            })

        # 制定执行计划
        reasoning_steps.append({
            'step': len(reasoning_steps) + 1,
            'type': 'planning',
            'description': '制定执行计划',
            'content': f"按顺序调用工具: {', '.join(required_tools) if required_tools else '无需调用工具'}"
        })

        return {
            'input_text': input_text,
            'reasoning_steps': reasoning_steps,
            'required_tools': required_tools,
            'estimated_steps': len(required_tools) + 2,  # 工具调用 + 分析 + 总结
            'complexity_level': self._assess_complexity(input_text)
        }

    def _assess_complexity(self, input_text: str) -> str:
        """
        评估问题复杂度

        Args:
            input_text: 输入文本

        Returns:
            str: 复杂度级别
        """
        input_lower = input_text.lower()
        complexity_indicators = {
            'high': ['计算', '然后', '接着', '分析', '比较', '总结', '多个', '复杂'],
            'medium': ['搜索', '查找', '时间', '日期', '统计'],
            'low': ['你好', '谢谢', '简单', '直接']
        }

        high_score = sum(1 for indicator in complexity_indicators['high'] if indicator in input_lower)
        medium_score = sum(1 for indicator in complexity_indicators['medium'] if indicator in input_lower)
        low_score = sum(1 for indicator in complexity_indicators['low'] if indicator in input_lower)

        if high_score >= 2:
            return '高'
        elif medium_score >= 2 or high_score >= 1:
            return '中'
        else:
            return '低'

    def get_agent_capabilities(self) -> Dict[str, Any]:
        """
        获取Agent能力描述

        Returns:
            Dict[str, Any]: 能力描述
        """
        return {
            'agent_type': 'ReAct Agent',
            'description': '结合推理和行动的智能代理，适合复杂任务处理',
            'strengths': [
                '强大的推理能力',
                '结构化思考过程',
                '复杂任务分解',
                '透明决策过程',
                '更好的错误恢复',
                '支持多步推理'
            ],
            'limitations': [
                '执行时间相对较长',
                '需要更多计算资源',
                '对提示词敏感',
                '可能过度思考简单问题'
            ],
            'ideal_use_cases': [
                '复杂的多步任务',
                '需要深度推理的问题',
                '决策制定任务',
                '问题求解',
                '数据分析和解释'
            ],
            'supported_tools': [tool.name for tool in self.tools],
            'llm_provider': self.config.llm.default_provider,
            'memory_type': self.config.memory.memory_type,
            'reasoning_framework': 'ReAct (Reasoning and Acting)'
        }

    def get_usage_examples(self) -> List[Dict[str, str]]:
        """
        获取使用示例

        Returns:
            List[Dict[str, str]]: 使用示例列表
        """
        examples = [
            {
                'input': '帮我计算一下这个项目的预算：人工成本5000，材料费用3000，然后查询一下市场上类似项目的价格',
                'expected_behavior': '1. 使用计算器工具计算总预算 2. 使用搜索工具查询市场价格 3. 综合分析给出建议'
            },
            {
                'input': '现在几点了？如果下午3点前，帮我查询一下今天北京的天气情况',
                'expected_behavior': '1. 使用日期时间工具获取当前时间 2. 根据时间决定是否查询天气 3. 使用天气工具查询北京天气'
            },
            {
                'input': '分析这段文字的情感倾向，并统计其中的关键词数量："今天天气真好，我很开心能够完成这个项目"',
                'expected_behavior': '1. 使用文本处理工具进行情感分析 2. 使用文本处理工具统计关键词 3. 综合分析结果'
            }
        ]

        # 根据可用工具添加更多示例
        tool_names = [tool.name for tool in self.tools]

        if 'calculator' in tool_names and 'web_search' in tool_names:
            examples.append({
                'input': '计算 compound interest 公式，然后搜索相关的理财建议',
                'expected_behavior': '1. 使用计算器工具进行复利计算 2. 使用搜索工具查找理财建议 3. 提供综合建议'
            })

        return examples

    def get_prompt_template_info(self) -> Dict[str, Any]:
        """
        获取提示词模板信息

        Returns:
            Dict[str, Any]: 提示词模板信息
        """
        return {
            'template_type': 'ReAct (Reasoning and Acting)',
            'description': '推理-行动-观察循环模板，支持复杂推理过程',
            'structure': [
                '1. Thought: 深度分析问题',
                '2. Action: 选择合适的工具',
                '3. Action Input: 准备工具参数',
                '4. Observation: 观察执行结果',
                '5. 循环直到获得足够信息',
                '6. Thought: 形成最终答案',
                '7. Final Answer: 给出最终结论'
            ],
            'key_components': {
                'thought_process': 'Thought: 详细的推理思考过程',
                'action_selection': 'Action: 基于思考选择工具',
                'parameter_preparation': 'Action Input: 准确的参数输入',
                'result_observation': 'Observation: 仔细观察结果',
                'iterative_refinement': '循环: 必要时重复思考-行动',
                'final_synthesis': 'Final Answer: 综合所有信息得出答案'
            },
            'advantages': [
                '深度思考能力',
                '复杂任务处理',
                '透明决策过程',
                '自我纠正能力',
                '结构化推理'
            ],
            'best_practices': [
                '每个Thought都应清晰说明理由',
                'Action Input应包含所有必要参数',
                '仔细分析Observation的结果',
                '避免不必要的工具调用',
                '在Final Answer中总结推理过程'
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

        # 分析任务复杂度
        complexity = self._assess_complexity(task_description)
        optimization_suggestions['analysis']['complexity_level'] = complexity

        # 基于复杂度的建议
        if complexity == '高':
            optimization_suggestions['recommendations'].append({
                'category': '迭代配置',
                'suggestion': '增加max_iterations到20-30',
                'reason': '复杂任务需要更多推理步骤'
            })
            optimization_suggestions['recommendations'].append({
                'category': '记忆配置',
                'suggestion': '增加记忆容量到3000-5000 tokens',
                'reason': '复杂任务需要保持更多上下文信息'
            })
            optimization_suggestions['recommendations'].append({
                'category': '调试配置',
                'suggestion': '启用save_intermediate_steps',
                'reason': '复杂任务调试需要查看中间步骤'
            })

        elif complexity == '中':
            optimization_suggestions['recommendations'].append({
                'category': '迭代配置',
                'suggestion': '设置max_iterations为15-20',
                'reason': '中等复杂度任务适中的迭代次数'
            })

        else:  # 低复杂度
            optimization_suggestions['recommendations'].append({
                'category': '性能优化',
                'suggestion': '考虑使用Zero Shot Agent',
                'reason': '简单任务使用ReAct可能过度复杂'
            })

        # 任务类型特定建议
        task_lower = task_description.lower()

        if any(word in task_lower for word in ['实时', '快速', '即时']):
            optimization_suggestions['recommendations'].append({
                'category': '性能优化',
                'suggestion': '降低LLM温度参数到0.1-0.3',
                'reason': '实时任务需要更快速、确定的响应'
            })

        if any(word in task_lower for word in ['创意', '头脑风暴', '设计']):
            optimization_suggestions['recommendations'].append({
                'category': '创造性配置',
                'suggestion': '增加LLM温度参数到0.8-1.0',
                'reason': '创意任务需要更多样化的思考'
            })

        if any(word in task_lower for word in ['准确', '精确', '详细']):
            optimization_suggestions['recommendations'].append({
                'category': '精确性配置',
                'suggestion': '降低LLM温度参数到0.1-0.2',
                'reason': '精确任务需要更确定的输出'
            })

        return optimization_suggestions

    def get_debug_info(self) -> Dict[str, Any]:
        """
        获取调试信息

        Returns:
            Dict[str, Any]: 调试信息
        """
        return {
            'agent_type': 'ReAct Agent',
            'configuration': {
                'max_iterations': self.config.max_iterations,
                'verbose': self.config.verbose,
                'handle_parsing_errors': self.config.handle_parsing_errors,
                'save_intermediate_steps': self.config.save_intermediate_steps
            },
            'prompt_template': {
                'type': type(self.prompt_template).__name__,
                'input_variables': self.prompt_template.input_variables,
                'template_length': len(self.prompt_template.template) if hasattr(self.prompt_template, 'template') else 'unknown'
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
            'performance_stats': self.get_performance_stats(),
            'reasoning_capabilities': {
                'framework': 'ReAct',
                'supports_multi_step_reasoning': True,
                'supports_error_recovery': True,
                'supports_complex_planning': True
            }
        }    
    def _create_simplified_agent(self):
        """
        创建简化版ReAct Agent（当标准导入失败时使用）

        Returns:
            SimplifiedReActAgent: 简化版Agent实例
        """
        try:
            # 创建一个简化的Agent包装器
            return SimplifiedReActAgent(
                llm=self.llm,
                tools=list(self.tools),
                memory=self.memory,
                config=self.config
            )
        except Exception as e:
            raise AgentDemoException(f"简化版ReAct Agent创建失败: {str(e)}")
