"""
基础工具集实现
包含搜索、计算、时间等常用工具
"""
import asyncio
import time
import math
import json
from datetime import datetime
from typing import Any, Dict, List
import httpx

from models.base import BaseTool, ToolResult


class CalculatorTool(BaseTool):
    """计算器工具"""

    name = "calculator"
    description = "执行数学计算，支持加减乘除、幂运算、三角函数等"
    parameters = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "要计算的数学表达式，例如：2+3*4, sin(0.5), 2^10"
            }
        },
        "required": ["expression"]
    }

    async def execute(self, expression: str, **kwargs) -> ToolResult:
        """执行数学计算"""
        start_time = time.time()
        try:
            # 安全的数学表达式求值
            allowed_names = {
                k: v for k, v in math.__dict__.items()
                if not k.startswith("_")
            }
            allowed_names.update({
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sum': sum, 'len': len, 'int': int, 'float': float
            })

            # 替换常见的数学符号
            expression = expression.replace('^', '**')

            result = eval(expression, {"__builtins__": {}}, allowed_names)
            execution_time = time.time() - start_time

            return ToolResult(
                tool_name=self.name,
                success=True,
                result=str(result),
                execution_time=execution_time
            )
        except Exception as e:
            return ToolResult(
                tool_name=self.name,
                success=False,
                result=None,
                error=f"计算错误: {str(e)}",
                execution_time=time.time() - start_time
            )


class WebSearchTool(BaseTool):
    """网络搜索工具"""

    name = "web_search"
    description = "使用搜索引擎在网络上搜索信息"
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索查询关键词"
            },
            "num_results": {
                "type": "integer",
                "description": "返回结果数量，默认5个",
                "default": 5
            }
        },
        "required": ["query"]
    }

    async def execute(self, query: str, num_results: int = 5, **kwargs) -> ToolResult:
        """执行网络搜索"""
        start_time = time.time()
        try:
            from config import settings

            if not settings.SERPER_API_KEY:
                return ToolResult(
                    tool_name=self.name,
                    success=False,
                    result=None,
                    error="未配置SERPER_API_KEY，无法使用搜索功能"
                )

            url = "https://google.serper.dev/search"
            headers = {
                'X-API-KEY': settings.SERPER_API_KEY,
                'Content-Type': 'application/json'
            }
            payload = {"q": query, "num": num_results}

            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

            # 格式化搜索结果
            results = []
            for item in data.get("organic", [])[:num_results]:
                results.append({
                    "title": item.get("title", ""),
                    "link": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                    "position": item.get("position", 0)
                })

            execution_time = time.time() - start_time
            return ToolResult(
                tool_name=self.name,
                success=True,
                result=results,
                execution_time=execution_time
            )
        except Exception as e:
            return ToolResult(
                tool_name=self.name,
                success=False,
                result=None,
                error=f"搜索失败: {str(e)}",
                execution_time=time.time() - start_time
            )


class WeatherTool(BaseTool):
    """天气查询工具"""

    name = "weather"
    description = "查询指定城市的天气信息"
    parameters = {
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "城市名称，例如：北京、上海、New York"
            }
        },
        "required": ["city"]
    }

    async def execute(self, city: str, **kwargs) -> ToolResult:
        """查询天气信息"""
        start_time = time.time()
        try:
            from config import settings

            # 模拟天气数据（实际应用中调用真实天气API）
            weather_data = {
                "city": city,
                "temperature": f"{15 + hash(city) % 20}°C",
                "humidity": f"{40 + hash(city) % 40}%",
                "weather": ["晴朗", "多云", "小雨"][hash(city) % 3],
                "wind": f"{5 + hash(city) % 15} km/h",
                "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            execution_time = time.time() - start_time
            return ToolResult(
                tool_name=self.name,
                success=True,
                result=weather_data,
                execution_time=execution_time
            )
        except Exception as e:
            return ToolResult(
                tool_name=self.name,
                success=False,
                result=None,
                error=f"天气查询失败: {str(e)}",
                execution_time=time.time() - start_time
            )


class DateTimeTool(BaseTool):
    """日期时间工具"""

    name = "datetime"
    description = "获取当前日期时间，或进行日期时间计算"
    parameters = {
        "type": "object",
        "properties": {
            "operation": {
                "type": "string",
                "enum": ["current", "format", "calculate"],
                "description": "操作类型：current(当前时间)、format(格式化)、calculate(计算)"
            },
            "format": {
                "type": "string",
                "description": "日期时间格式，例如：%Y-%m-%d %H:%M:%S"
            },
            "calculation": {
                "type": "string",
                "description": "计算表达式，例如：+7 days, -2 hours"
            }
        },
        "required": ["operation"]
    }

    async def execute(self, operation: str, **kwargs) -> ToolResult:
        """执行日期时间操作"""
        start_time = time.time()
        try:
            now = datetime.now()

            if operation == "current":
                result = {
                    "timestamp": now.isoformat(),
                    "formatted": now.strftime("%Y-%m-%d %H:%M:%S"),
                    "unix_timestamp": int(now.timestamp())
                }
            elif operation == "format":
                format_str = kwargs.get("format", "%Y-%m-%d %H:%M:%S")
                result = now.strftime(format_str)
            elif operation == "calculate":
                # 简化的日期计算，实际应用中可以使用更复杂的逻辑
                calc_expr = kwargs.get("calculation", "")
                result = f"日期计算功能待实现: {calc_expr}"
            else:
                raise ValueError(f"不支持的操作: {operation}")

            execution_time = time.time() - start_time
            return ToolResult(
                tool_name=self.name,
                success=True,
                result=result,
                execution_time=execution_time
            )
        except Exception as e:
            return ToolResult(
                tool_name=self.name,
                success=False,
                result=None,
                error=f"日期时间操作失败: {str(e)}",
                execution_time=time.time() - start_time
            )


class TextProcessingTool(BaseTool):
    """文本处理工具"""

    name = "text_processing"
    description = "文本处理功能：字数统计、格式转换、编码检测等"
    parameters = {
        "type": "object",
        "properties": {
            "text": {
                "type": "string",
                "description": "要处理的文本内容"
            },
            "operation": {
                "type": "string",
                "enum": ["count", "upper", "lower", "reverse", "extract_urls"],
                "description": "处理操作类型"
            }
        },
        "required": ["text", "operation"]
    }

    async def execute(self, text: str, operation: str, **kwargs) -> ToolResult:
        """执行文本处理"""
        start_time = time.time()
        try:
            if operation == "count":
                result = {
                    "characters": len(text),
                    "words": len(text.split()),
                    "lines": text.count('\n') + 1,
                    "spaces": text.count(' ')
                }
            elif operation == "upper":
                result = text.upper()
            elif operation == "lower":
                result = text.lower()
            elif operation == "reverse":
                result = text[::-1]
            elif operation == "extract_urls":
                import re
                url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
                urls = re.findall(url_pattern, text)
                result = urls
            else:
                raise ValueError(f"不支持的操作: {operation}")

            execution_time = time.time() - start_time
            return ToolResult(
                tool_name=self.name,
                success=True,
                result=result,
                execution_time=execution_time
            )
        except Exception as e:
            return ToolResult(
                tool_name=self.name,
                success=False,
                result=None,
                error=f"文本处理失败: {str(e)}",
                execution_time=time.time() - start_time
            )