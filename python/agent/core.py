"""
AI Agent核心实现
包含规划、执行、记忆管理等核心功能
"""
import asyncio
import json
from typing import List, Dict, Any, Optional
import logging

from models.base import Message, Role, AgentState, ToolResult
from llm.providers import LLMFactory
from memory.memory_manager import MemoryManager
from tools.basic_tools import (
    CalculatorTool, WebSearchTool, WeatherTool,
    DateTimeTool, TextProcessingTool
)
from config import settings

# 配置日志
logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL))
logger = logging.getLogger(__name__)


class AIAgent:
    """AI Agent主类"""

    def __init__(self, llm_provider: str = None, model: str = None):
        # 初始化LLM
        self.llm = LLMFactory.create_llm(llm_provider, model)

        # 初始化记忆管理器
        self.memory_manager = MemoryManager()

        # 初始化工具集
        self.tools = {
            "calculator": CalculatorTool(),
            "web_search": WebSearchTool(),
            "weather": WeatherTool(),
            "datetime": DateTimeTool(),
            "text_processing": TextProcessingTool(),
        }

        # 初始化Agent状态
        self.state = AgentState(max_steps=settings.MAX_STEPS)

        # 系统提示词
        self.system_prompt = self._get_system_prompt()

    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        return f"""
你是一个智能AI助手，可以帮助用户完成各种任务。

你的能力包括：
- 使用计算器进行数学计算
- 搜索网络信息
- 查询天气信息
- 处理日期时间
- 文本处理和分析

当前配置：
- 最大执行步骤：{settings.MAX_STEPS}
- 支持的工具：{list(self.tools.keys())}

## 工具使用指南

当你需要使用工具时，请按以下格式输出：

```json
{{
    "tool_calls": [
        {{
            "tool": "工具名称",
            "arguments": {{
                "参数名": "参数值"
            }}
        }}
    ]
}}
```

## 可用工具详情

1. **calculator** - 数学计算
   - 参数：expression (要计算的数学表达式)
   - 例如：{{"tool": "calculator", "arguments": {{"expression": "2+3*4"}}}}

2. **weather** - 天气查询
   - 参数：city (城市名称)
   - 例如：{{"tool": "weather", "arguments": {{"city": "北京"}}}}

3. **datetime** - 日期时间
   - 参数：operation ("current", "format", "calculate")
   - 例如：{{"tool": "datetime", "arguments": {{"operation": "current"}}}}

4. **text_processing** - 文本处理
   - 参数：text, operation ("count", "upper", "lower", "reverse", "extract_urls")
   - 例如：{{"tool": "text_processing", "arguments": {{"text": "Hello", "operation": "count"}}}}

5. **web_search** - 网络搜索
   - 参数：query, num_results (可选)
   - 例如：{{"tool": "web_search", "arguments": {{"query": "Python教程"}}}}

请根据用户需求选择合适的工具，提供准确和有用的回答。如果需要多个步骤，请按逻辑顺序执行。
"""

    async def process_message(self, user_message: str, console=None) -> str:
        """处理用户消息"""
        try:
            if console:
                console.print(f"\n🧠 [推理阶段] AI Agent正在分析用户需求...", style="blue")

            # 添加用户消息到状态
            user_msg = Message(role=Role.USER, content=user_message)
            self.state.messages.append(user_msg)

            # 获取上下文
            context = await self.memory_manager.get_context_window()

            # 构建完整提示词
            messages = [
                Message(role=Role.SYSTEM, content=self.system_prompt),
                Message(role=Role.USER, content=f"""
用户问题：{user_message}

相关上下文：
{context}

请分析用户需求并选择合适的工具来回答问题。如果不需要使用工具，请直接回答。
                """)
            ]

            if console:
                console.print("  📝 正在生成工具调用计划...", style="yellow")

            # 获取LLM响应
            response = await self.llm.chat(messages)

            if console:
                console.print(f"  🤖 LLM思考过程: {response[:150]}...", style="dim")

            # 解析是否需要使用工具
            tool_calls = self._parse_tool_calls(response)

            if tool_calls:
                if console:
                    console.print(f"  🎯 识别到 {len(tool_calls)} 个工具调用需求", style="green")

                # 执行工具调用
                tool_results = await self._execute_tools(tool_calls, console)

                # 基于工具结果生成最终回答
                if console:
                    console.print("📝 [生成回答] 基于工具执行结果生成最终回答...", style="yellow")

                final_response = await self._generate_final_response(
                    user_message, tool_calls, tool_results
                )
            else:
                if console:
                    console.print("  💬 直接回答，无需使用工具", style="yellow")
                final_response = response

            # 添加助手响应到状态
            assistant_msg = Message(role=Role.ASSISTANT, content=final_response)
            self.state.messages.append(assistant_msg)

            # 保存到记忆
            await self.memory_manager.add_memory(
                f"用户：{user_message}\n助手：{final_response}",
                "short_term",
                tags=["conversation"]
            )

            return final_response

        except Exception as e:
            error_msg = f"处理消息时发生错误：{str(e)}"
            logger.error(error_msg)
            if console:
                console.print(f"❌ 处理失败: {error_msg}", style="red")
            return error_msg

    def _parse_tool_calls(self, response: str) -> List[Dict[str, Any]]:
        """解析LLM响应中的工具调用"""
        tool_calls = []
        logger.info(f"解析LLM响应中的工具调用: {response[:200]}...")

        # 尝试多种解析方式
        parsing_methods = [
            self._parse_json_code_block,
            self._parse_direct_json,
            self._parse_tool_mentions
        ]

        for method in parsing_methods:
            try:
                tool_calls = method(response)
                if tool_calls:
                    logger.info(f"成功解析到 {len(tool_calls)} 个工具调用")
                    break
            except Exception as e:
                logger.debug(f"解析方法失败: {e}")
                continue

        return tool_calls

    def _parse_json_code_block(self, response: str) -> List[Dict[str, Any]]:
        """解析JSON代码块"""
        tool_calls = []

        if "```json" in response:
            try:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                if json_end == -1:
                    json_end = len(response)
                json_str = response[json_start:json_end].strip()

                tool_data = json.loads(json_str)

                if isinstance(tool_data, dict) and "tool_calls" in tool_data:
                    tool_calls = tool_data["tool_calls"]
                elif isinstance(tool_data, dict) and "tool" in tool_data:
                    tool_calls = [tool_data]

            except json.JSONDecodeError as e:
                logger.warning(f"无法解析JSON代码块: {e}")

        return tool_calls

    def _parse_direct_json(self, response: str) -> List[Dict[str, Any]]:
        """解析直接的JSON"""
        try:
            # 尝试找到JSON对象
            json_start = response.find("{")
            if json_start == -1:
                return []

            # 找到匹配的结束括号
            brace_count = 0
            for i in range(json_start, len(response)):
                if response[i] == "{":
                    brace_count += 1
                elif response[i] == "}":
                    brace_count -= 1
                    if brace_count == 0:
                        json_str = response[json_start:i+1]
                        tool_data = json.loads(json_str)

                        if isinstance(tool_data, dict) and "tool_calls" in tool_data:
                            return tool_data["tool_calls"]
                        elif isinstance(tool_data, dict) and "tool" in tool_data:
                            return [tool_data]
                        break
        except json.JSONDecodeError:
            pass

        return []

    def _parse_tool_mentions(self, response: str) -> List[Dict[str, Any]]:
        """解析工具提及（当LLM没有正确输出JSON时的后备方案）"""
        tool_calls = []

        # 检查计算相关的关键词
        if any(word in response.lower() for word in ["计算", "算", "加", "减", "乘", "除", "+", "-", "*", "/", "="]):
            # 尝试提取数学表达式
            import re
            math_pattern = r'[\d+\-*/()^\s\.]+'
            matches = re.findall(math_pattern, response)
            if matches:
                # 简单启发式：取最后一个看起来像数学表达式的匹配
                for match in reversed(matches):
                    if any(op in match for op in ['+', '-', '*', '/', '^']) and len(match) > 1:
                        tool_calls.append({
                            "tool": "calculator",
                            "arguments": {"expression": match}
                        })
                        break

        # 检查天气相关关键词
        if any(word in response.lower() for word in ["天气", "气温", "温度", "下雨", "晴天"]):
            # 尝试提取城市名
            import re
            city_pattern = r'([\u4e00-\u9fa5]{2,4}|[A-Za-z\s]{2,20})(?:的|市)?天气'
            matches = re.findall(city_pattern, response)
            if matches:
                tool_calls.append({
                    "tool": "weather",
                    "arguments": {"city": matches[0].strip()}
                })

        # 检查时间相关关键词
        if any(word in response.lower() for word in ["时间", "几点", "现在", "当前", "日期", "今天"]):
            tool_calls.append({
                "tool": "datetime",
                "arguments": {"operation": "current"}
            })

        return tool_calls

    async def _execute_tools(self, tool_calls: List[Dict[str, Any]], console=None) -> List[ToolResult]:
        """执行工具调用"""
        results = []

        if console:
            console.print("\n🔧 [工具调用阶段] 开始执行工具调用...", style="yellow")

        # 并发执行工具调用
        semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_TOOLS)

        async def execute_single_tool(tool_call, index):
            async with semaphore:
                tool_name = tool_call.get("tool")
                tool_args = tool_call.get("arguments", {})

                if console:
                    console.print(f"  📋 [{index+1}] 调用工具: {tool_name}", style="cyan")
                    console.print(f"     参数: {tool_args}", style="dim")

                if tool_name in self.tools:
                    try:
                        if console:
                            console.print(f"  ⏳ 正在执行 {tool_name}...", style="yellow")
                            result = await self.tools[tool_name].execute(**tool_args)
                        else:
                            result = await self.tools[tool_name].execute(**tool_args)

                        if console:
                            if result.success:
                                console.print(f"  ✅ [{index+1}] {tool_name} 执行成功", style="green")
                                console.print(f"     结果: {result.result}", style="dim")
                            else:
                                console.print(f"  ❌ [{index+1}] {tool_name} 执行失败", style="red")
                                console.print(f"     错误: {result.error}", style="red")
                            if result.execution_time:
                                console.print(f"     耗时: {result.execution_time:.3f}s", style="dim")
                        return result
                    except Exception as e:
                        error_result = ToolResult(
                            tool_name=tool_name,
                            success=False,
                            result=None,
                            error=f"工具执行异常：{str(e)}"
                        )
                        if console:
                            console.print(f"  ❌ [{index+1}] {tool_name} 执行异常", style="red")
                            console.print(f"     异常: {str(e)}", style="red")
                        return error_result
                else:
                    error_result = ToolResult(
                        tool_name=tool_name,
                        success=False,
                        result=None,
                        error=f"未知工具：{tool_name}"
                    )
                    if console:
                        console.print(f"  ❌ [{index+1}] 未知工具: {tool_name}", style="red")
                    return error_result

        # 并发执行所有工具调用
        tasks = [execute_single_tool(call, i) for i, call in enumerate(tool_calls)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # 处理异常结果
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(ToolResult(
                    tool_name=tool_calls[i].get("tool", "unknown"),
                    success=False,
                    result=None,
                    error=f"工具执行异常：{str(result)}"
                ))
                if console:
                    console.print(f"  ❌ [{i+1}] 工具执行异常: {str(result)}", style="red")
            else:
                processed_results.append(result)

        if console:
            console.print(f"\n📊 [工具调用总结] 共执行 {len(processed_results)} 个工具调用", style="blue")

        return processed_results

    async def _generate_final_response(self, user_message: str,
                                    tool_calls: List[Dict[str, Any]],
                                    tool_results: List[ToolResult]) -> str:
        """基于工具结果生成最终响应"""

        # 构建工具结果摘要
        tool_summary = []
        for call, result in zip(tool_calls, tool_results):
            tool_summary.append(f"""
工具：{call.get('tool')}
参数：{call.get('arguments', {})}
结果：{result.result if result.success else result.error}
""")

        messages = [
            Message(role=Role.SYSTEM, content=self.system_prompt),
            Message(role=Role.USER, content=user_message),
            Message(role=Role.ASSISTANT, content=f"我使用了以下工具来回答你的问题：\n" + "\n".join(tool_summary)),
        ]

        # 生成最终响应
        final_prompt = f"""
基于以下工具执行结果，请给用户一个清晰、有用的回答：

工具调用：
{chr(10).join(tool_summary)}

请基于这些结果，直接回答用户的原始问题：{user_message}
"""

        messages.append(Message(role=Role.USER, content=final_prompt))

        final_response = await self.llm.chat(messages)
        return final_response

    async def get_state(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return {
            "messages": [msg.dict() for msg in self.state.messages],
            "current_step": self.state.current_step,
            "max_steps": self.state.max_steps,
            "is_completed": self.state.is_completed,
            "memory_summary": await self.memory_manager.compress_memory(),
            "available_tools": list(self.tools.keys())
        }

    async def reset(self):
        """重置Agent状态"""
        self.state = AgentState(max_steps=settings.MAX_STEPS)
        # 保留长期记忆，清理短期记忆
        self.memory_manager.short_term_memory.clear()
        self.memory_manager.episodic_memory.clear()

    async def add_custom_tool(self, tool):
        """添加自定义工具"""
        self.tools[tool.name] = tool
        logger.info(f"已添加自定义工具：{tool.name}")

    def get_available_tools(self) -> List[str]:
        """获取可用工具列表"""
        return list(self.tools.keys())