"""
工具基类模块
定义了所有工具的基础接口和通用功能

这个模块提供了：
1. BaseCustomTool: 所有自定义工具的基类
2. ToolResult: 标准化的工具返回结果
3. ToolError: 工具执行错误
4. 工具装饰器和工具注册机制
"""

import time
import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union, Callable, Type
from dataclasses import dataclass, field
from functools import wraps

from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field

from ..utils.logger import LoggerMixin, log_execution_time, log_function_call
from ..utils.exceptions import ToolExecutionError


@dataclass
class ToolResult:
    """
    工具执行结果类

    提供标准化的工具返回格式，包含执行状态、结果数据和元数据
    """

    success: bool = field(metadata={"description": "执行是否成功"})
    data: Any = field(default=None, metadata={"description": "工具返回的数据"})
    message: str = field(default="", metadata={"description": "执行结果描述"})
    execution_time: float = field(default=0.0, metadata={"description": "执行时间(秒)"})
    metadata: Dict[str, Any] = field(default_factory=dict, metadata={"description": "额外元数据"})

    @classmethod
    def success_result(cls, data: Any, message: str = "", **kwargs) -> "ToolResult":
        """创建成功结果"""
        return cls(
            success=True,
            data=data,
            message=message,
            **kwargs
        )

    @classmethod
    def error_result(cls, message: str, error: Exception = None, **kwargs) -> "ToolResult":
        """创建错误结果"""
        return cls(
            success=False,
            message=message,
            metadata={"error": str(error)} if error else {},
            **kwargs
        )

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "success": self.success,
            "data": self.data,
            "message": self.message,
            "execution_time": self.execution_time,
            "metadata": self.metadata
        }


class ToolError(Exception):
    """工具执行错误"""

    def __init__(self, message: str, tool_name: str = None, error_code: str = None):
        super().__init__(message)
        self.tool_name = tool_name
        self.error_code = error_code
        self.message = message


class BaseCustomTool(BaseTool, LoggerMixin, ABC):
    """
    自定义工具基类

    所有自定义工具都应该继承这个基类，它提供了：
    1. 标准化的工具接口
    2. 内置的日志功能
    3. 性能监控
    4. 错误处理
    5. 参数验证
    6. 异步执行支持
    """

    # 工具元数据
    name: str = field(metadata={"description": "工具名称"})
    description: str = field(metadata={"description": "工具描述"})
    category: str = field(default="general", metadata={"description": "工具分类"})
    version: str = field(default="1.0.0", metadata={"description": "工具版本"})
    author: str = field(default="LangChain Agent", metadata={"description": "工具作者"})

    # 执行配置
    timeout: int = field(default=60, metadata={"description": "超时时间(秒)"})
    max_retries: int = field(default=3, metadata={"description": "最大重试次数"})
    async_enabled: bool = field(default=False, metadata={"description": "是否支持异步执行"})

    # LangChain工具所需的字段
    args_schema: Optional[Type[BaseModel]] = None

    def __init__(self, **kwargs):
        """初始化工具"""
        super().__init__(**kwargs)
        self._setup_tool()

    def _setup_tool(self):
        """设置工具"""
        self.log_info(f"初始化工具: {self.name}")

        # 验证工具配置
        self._validate_tool_config()

        # 初始化工具特定资源
        self._initialize_resources()

    def _validate_tool_config(self):
        """验证工具配置"""
        if not self.name:
            raise ToolError("工具名称不能为空", self.name)

        if not self.description:
            raise ToolError("工具描述不能为空", self.name)

        if self.timeout <= 0:
            raise ToolError("超时时间必须大于0", self.name)

        if self.max_retries < 0:
            raise ToolError("最大重试次数不能小于0", self.name)

    def _initialize_resources(self):
        """初始化工具资源（子类可重写）"""
        pass

    @abstractmethod
    def _execute(self, **kwargs) -> ToolResult:
        """
        执行工具逻辑（子类必须实现）

        Args:
            **kwargs: 工具参数

        Returns:
            ToolResult: 执行结果
        """
        pass

    def _run(self, *args, **kwargs) -> str:
        """
        LangChain工具接口的同步执行方法

        Args:
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            str: 执行结果的字符串表示
        """
        return self._execute_with_monitoring(*args, **kwargs).to_json()

    async def _arun(self, *args, **kwargs) -> str:
        """
        LangChain工具接口的异步执行方法

        Args:
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            str: 执行结果的字符串表示
        """
        if not self.async_enabled:
            # 如果不支持异步，则在同步中执行
            result = self._execute_with_monitoring(*args, **kwargs)
            return result.to_json()

        return await self._execute_async_with_monitoring(*args, **kwargs)

    @log_execution_time
    def _execute_with_monitoring(self, *args, **kwargs) -> ToolResult:
        """
        带监控的同步执行

        Args:
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            ToolResult: 执行结果
        """
        start_time = time.time()
        tool_name = self.name

        try:
            self.log_debug(f"开始执行工具: {tool_name}, 参数: {kwargs}")

            # 验证参数
            validated_args = self._validate_arguments(*args, **kwargs)

            # 执行工具逻辑
            result = self._execute(**validated_args)

            # 记录执行时间
            execution_time = time.time() - start_time
            result.execution_time = execution_time

            if result.success:
                self.log_info(f"工具执行成功: {tool_name}, 耗时: {execution_time:.2f}秒")
            else:
                self.log_warning(f"工具执行失败: {tool_name}, 错误: {result.message}")

            return result

        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"工具执行异常: {tool_name}, 错误: {str(e)}"
            self.log_error(error_msg)

            return ToolResult.error_result(
                message=error_msg,
                error=e,
                execution_time=execution_time
            )

    async def _execute_async_with_monitoring(self, *args, **kwargs) -> ToolResult:
        """
        带监控的异步执行

        Args:
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            ToolResult: 执行结果
        """
        start_time = time.time()
        tool_name = self.name

        try:
            self.log_debug(f"开始异步执行工具: {tool_name}, 参数: {kwargs}")

            # 验证参数
            validated_args = self._validate_arguments(*args, **kwargs)

            # 异步执行工具逻辑
            if hasattr(self, '_execute_async'):
                result = await self._execute_async(**validated_args)
            else:
                # 如果没有异步实现，则在线程池中执行同步方法
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(None, self._execute, **validated_args)

            # 记录执行时间
            execution_time = time.time() - start_time
            result.execution_time = execution_time

            if result.success:
                self.log_info(f"异步工具执行成功: {tool_name}, 耗时: {execution_time:.2f}秒")
            else:
                self.log_warning(f"异步工具执行失败: {tool_name}, 错误: {result.message}")

            return result

        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"异步工具执行异常: {tool_name}, 错误: {str(e)}"
            self.log_error(error_msg)

            return ToolResult.error_result(
                message=error_msg,
                error=e,
                execution_time=execution_time
            )

    def _validate_arguments(self, *args, **kwargs) -> Dict[str, Any]:
        """
        验证和转换参数（子类可重写）

        Args:
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            Dict[str, Any]: 验证后的参数字典
        """
        # 如果有参数模式，使用Pydantic验证
        if self.args_schema:
            if args:
                # 如果有位置参数，尝试将它们转换为关键字参数
                schema_fields = list(self.args_schema.__fields__.keys())
                if len(args) <= len(schema_fields):
                    for i, arg in enumerate(args):
                        field_name = schema_fields[i]
                        kwargs[field_name] = arg

            # 验证参数
            try:
                validated = self.args_schema(**kwargs)
                return validated.dict()
            except Exception as e:
                raise ToolExecutionError(
                    f"参数验证失败: {str(e)}",
                    tool_name=self.name
                )

        return kwargs

    def get_tool_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "version": self.version,
            "author": self.author,
            "timeout": self.timeout,
            "max_retries": self.max_retries,
            "async_enabled": self.async_enabled,
            "args_schema": self.args_schema.__name__ if self.args_schema else None,
        }

    def test_tool(self, test_input: Any = None) -> ToolResult:
        """
        测试工具功能

        Args:
            test_input: 测试输入

        Returns:
            ToolResult: 测试结果
        """
        self.log_info(f"开始测试工具: {self.name}")

        try:
            if test_input is None:
                test_input = self._get_default_test_input()

            result = self._execute_with_monitoring(**test_input)

            if result.success:
                self.log_info(f"工具测试成功: {self.name}")
            else:
                self.log_warning(f"工具测试失败: {self.name}, 错误: {result.message}")

            return result

        except Exception as e:
            error_msg = f"工具测试异常: {self.name}, 错误: {str(e)}"
            self.log_error(error_msg)
            return ToolResult.error_result(error_msg, e)

    def _get_default_test_input(self) -> Dict[str, Any]:
        """
        获取默认测试输入（子类可重写）

        Returns:
            Dict[str, Any]: 默认测试参数
        """
        return {}


def tool_toolkit(
    name: str = None,
    description: str = None,
    category: str = "general",
    timeout: int = 60,
    async_enabled: bool = False
):
    """
    工具装饰器

    用于将普通函数转换为工具

    使用示例：
    @tool_toolkit(name="my_tool", description="我的工具")
    def my_function(input_text: str) -> str:
        return f"处理结果: {input_text}"
    """

    def decorator(func: Callable) -> BaseCustomTool:
        class DecoratedTool(BaseCustomTool):
            def __init__(self, **kwargs):
                # 设置工具元数据
                self.name = name or func.__name__
                self.description = description or func.__doc__ or "自定义工具"
                self.category = category
                self.timeout = timeout
                self.async_enabled = async_enabled

                super().__init__(**kwargs)

            def _execute(self, **kwargs) -> ToolResult:
                try:
                    # 调用原始函数
                    if asyncio.iscoroutinefunction(func) and not self.async_enabled:
                        # 如果是异步函数但工具不支持异步，则在事件循环中运行
                        loop = asyncio.get_event_loop()
                        result = loop.run_until_complete(func(**kwargs))
                    else:
                        result = func(**kwargs)

                    return ToolResult.success_result(
                        data=result,
                        message=f"工具 {self.name} 执行成功"
                    )

                except Exception as e:
                    return ToolResult.error_result(
                        message=f"工具 {self.name} 执行失败: {str(e)}",
                        error=e
                    )

            async def _execute_async(self, **kwargs) -> ToolResult:
                try:
                    if asyncio.iscoroutinefunction(func):
                        result = await func(**kwargs)
                    else:
                        # 如果是同步函数，在线程池中执行
                        loop = asyncio.get_event_loop()
                        result = await loop.run_in_executor(None, func, **kwargs)

                    return ToolResult.success_result(
                        data=result,
                        message=f"异步工具 {self.name} 执行成功"
                    )

                except Exception as e:
                    return ToolResult.error_result(
                        message=f"异步工具 {self.name} 执行失败: {str(e)}",
                        error=e
                    )

        return DecoratedTool()

    return decorator