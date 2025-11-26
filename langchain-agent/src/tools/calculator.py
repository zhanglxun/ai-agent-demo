"""
计算器工具模块
提供安全、可靠的数学计算功能

功能特性：
1. 支持基本算术运算
2. 支持高级数学函数（三角函数、对数、指数等）
3. 安全的表达式计算，防止代码注入
4. 详细的错误处理和提示
5. 支持变量和常量定义
6. 计算历史记录
"""

import math
import re
from typing import Any, Dict, List, Optional, Union, Type
from pydantic import BaseModel, Field, validator

from .base import BaseCustomTool, ToolResult
from ..utils.exceptions import ToolExecutionError


class CalculatorInput(BaseModel):
    """计算器工具的输入参数模式"""

    expression: str = Field(..., description="要计算的数学表达式")
    precision: int = Field(6, description="结果精度（小数位数）", ge=0, le=15)
    variables: Optional[Dict[str, float]] = Field(None, description="变量字典")

    @validator('expression')
    def validate_expression(cls, v):
        """验证表达式安全性"""
        # 检查危险字符
        dangerous_patterns = [
            r'import\s+',  # import语句
            r'exec\s*\(',  # exec函数
            r'eval\s*\(',  # eval函数
            r'__.*__',     # 双下划线方法
            r'open\s*\(',  # 文件操作
            r'file\s*\(',  # 文件操作
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, v, re.IGNORECASE):
                raise ValueError(f"表达式包含不安全的操作: {pattern}")

        return v


class CalculatorTool(BaseCustomTool):
    """
    计算器工具

    支持各种数学计算，包括：
    - 基本运算：加减乘除、幂运算、取模
    - 三角函数：sin, cos, tan, asin, acos, atan
    - 双曲函数：sinh, cosh, tanh
    - 对数函数：log, log10, log2, ln
    - 指数函数：exp, sqrt
    - 常量：pi, e
    - 其他：ceil, floor, round, abs
    """

    name: str = "calculator"
    description: str = "执行数学计算，支持基本算术运算和高级数学函数"
    category: str = "mathematics"
    version: str = "2.0.0"
    author: str = "LangChain Agent Team"

    # Pydantic参数模式
    args_schema: Type[BaseModel] = CalculatorInput

    def __init__(self, **kwargs):
        """初始化计算器工具"""
        # 计算历史
        self._calculation_history: List[Dict[str, Any]] = []
        super().__init__(**kwargs)

    def _initialize_resources(self):
        """初始化计算器资源"""
        # 定义安全数学环境
        self._safe_math_functions = {
            # 基本运算
            'abs': abs,
            'round': round,
            'min': min,
            'max': max,
            'sum': sum,
            'len': len,
            'pow': pow,

            # 数学常量
            'pi': math.pi,
            'e': math.e,
            'tau': math.tau,
            'inf': math.inf,
            'nan': math.nan,

            # 三角函数
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'asin': math.asin,
            'acos': math.acos,
            'atan': math.atan,
            'atan2': math.atan2,

            # 双曲函数
            'sinh': math.sinh,
            'cosh': math.cosh,
            'tanh': math.tanh,
            'asinh': math.asinh,
            'acosh': math.acosh,
            'atanh': math.atanh,

            # 对数函数
            'log': math.log,
            'log10': math.log10,
            'log2': math.log2,
            'ln': math.log,  # 自然对数的别名

            # 指数函数
            'exp': math.exp,
            'sqrt': math.sqrt,
            'pow': math.pow,

            # 其他函数
            'ceil': math.ceil,
            'floor': math.floor,
            'factorial': math.factorial,
            'gcd': math.gcd,
            'lcm': math.lcm,
            'degrees': math.degrees,
            'radians': math.radians,

            # 常用运算符函数
            'hypot': math.hypot,  # 计算斜边长度
            'fmod': math.fmod,    # 浮点数取模
            'frexp': math.frexp,  # 分解尾数和指数
            'ldexp': math.ldexp,  # 组合尾数和指数
            'modf': math.modf,    # 分解整数和小数部分
        }

        self.log_info(f"计算器工具初始化完成，支持 {len(self._safe_math_functions)} 个数学函数")

    def _execute(self, **kwargs) -> ToolResult:
        """
        执行数学计算

        Args:
            **kwargs: 包含expression, precision, variables等参数

        Returns:
            ToolResult: 计算结果
        """
        expression = kwargs.get('expression', '')
        precision = kwargs.get('precision', 6)
        variables = kwargs.get('variables', {})

        try:
            self.log_debug(f"开始计算表达式: {expression}")

            # 解析和计算表达式
            result = self._calculate_expression(expression, variables, precision)

            # 记录计算历史
            self._add_to_history(expression, result, variables)

            return ToolResult.success_result(
                data=result,
                message=f"计算结果: {result}",
                metadata={
                    "expression": expression,
                    "precision": precision,
                    "variables": variables,
                    "calculation_id": len(self._calculation_history)
                }
            )

        except Exception as e:
            error_msg = f"计算错误: {str(e)}"
            self.log_error(error_msg)
            return ToolResult.error_result(
                message=error_msg,
                error=e,
                metadata={"expression": expression}
            )

    def _calculate_expression(self, expression: str, variables: Dict[str, float], precision: int) -> float:
        """
        计算数学表达式

        Args:
            expression: 数学表达式
            variables: 变量字典
            precision: 结果精度

        Returns:
            float: 计算结果
        """
        # 预处理表达式
        processed_expression = self._preprocess_expression(expression, variables)

        # 创建安全的计算环境
        safe_env = self._create_safe_environment(variables)

        try:
            # 计算表达式
            result = eval(processed_expression, safe_env)

            # 验证结果
            if not isinstance(result, (int, float)):
                if isinstance(result, complex):
                    raise ValueError(f"计算结果为复数: {result}")
                else:
                    raise ValueError(f"计算结果类型无效: {type(result)}")

            # 检查结果是否有效
            if math.isnan(result):
                raise ValueError("计算结果为NaN")
            if math.isinf(result):
                raise ValueError("计算结果为无穷大")

            # 应用精度
            if precision >= 0:
                result = round(result, precision)

            return result

        except ZeroDivisionError:
            raise ValueError("除零错误")
        except OverflowError:
            raise ValueError("数值溢出")
        except ValueError as e:
            raise ValueError(f"数学错误: {str(e)}")
        except SyntaxError:
            raise ValueError("表达式语法错误")
        except Exception as e:
            raise ValueError(f"计算失败: {str(e)}")

    def _preprocess_expression(self, expression: str, variables: Dict[str, float]) -> str:
        """
        预处理数学表达式

        Args:
            expression: 原始表达式
            variables: 变量字典

        Returns:
            str: 处理后的表达式
        """
        # 移除多余的空格
        expression = expression.strip()

        # 替换变量
        for var_name, var_value in variables.items():
            # 使用词边界确保精确匹配
            pattern = r'\b' + re.escape(var_name) + r'\b'
            expression = re.sub(pattern, str(var_value), expression)

        # 处理常用数学符号
        symbol_replacements = {
            '×': '*',  # 乘号
            '÷': '/',  # 除号
            'π': 'pi',  # 圆周率
            '√': 'sqrt',  # 平方根
            '∑': 'sum',  # 求和
            '∏': 'prod',  # 求积
            '∞': 'inf',  # 无穷大
        }

        for symbol, replacement in symbol_replacements.items():
            expression = expression.replace(symbol, replacement)

        # 处理隐式乘法（如 "2pi" -> "2*pi"）
        expression = re.sub(r'(\d)([a-zA-Z_])', r'\1*\2', expression)
        expression = re.sub(r'([a-zA-Z_])(\d)', r'\1*\2', expression)

        # 处理括号前的隐式乘法（如 "2(pi+1)" -> "2*(pi+1)"）
        expression = re.sub(r'(\d)\(', r'\1*(', expression)
        expression = re.sub(r'\)(\d)', r')*\1', expression)

        return expression

    def _create_safe_environment(self, variables: Dict[str, float]) -> Dict[str, Any]:
        """
        创建安全的计算环境

        Args:
            variables: 变量字典

        Returns:
            Dict[str, Any]: 安全的计算环境
        """
        # 基础安全环境
        safe_env = {
            '__builtins__': {},  # 移除所有内置函数
            **self._safe_math_functions,  # 添加安全的数学函数
        }

        # 添加用户变量
        for var_name, var_value in variables.items():
            if isinstance(var_value, (int, float)):
                safe_env[var_name] = var_value
            else:
                raise ValueError(f"变量 {var_name} 的值必须是数字，当前类型: {type(var_value)}")

        return safe_env

    def _add_to_history(self, expression: str, result: float, variables: Dict[str, float]):
        """
        添加计算历史记录

        Args:
            expression: 表达式
            result: 结果
            variables: 变量
        """
        history_entry = {
            "id": len(self._calculation_history) + 1,
            "expression": expression,
            "result": result,
            "variables": variables.copy(),
            "timestamp": self._get_current_timestamp()
        }

        self._calculation_history.append(history_entry)

        # 限制历史记录数量
        max_history = 100
        if len(self._calculation_history) > max_history:
            self._calculation_history = self._calculation_history[-max_history:]

    def _get_current_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()

    def get_calculation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取计算历史

        Args:
            limit: 返回的历史记录数量限制

        Returns:
            List[Dict[str, Any]]: 计算历史记录
        """
        return self._calculation_history[-limit:] if limit > 0 else self._calculation_history

    def clear_history(self):
        """清空计算历史"""
        self._calculation_history.clear()
        self.log_info("计算历史已清空")

    def get_supported_functions(self) -> Dict[str, str]:
        """
        获取支持的数学函数列表

        Returns:
            Dict[str, str]: 函数名到描述的映射
        """
        function_descriptions = {
            # 基本运算
            'abs': '绝对值',
            'round': '四舍五入',
            'min': '最小值',
            'max': '最大值',
            'sum': '求和',
            'len': '长度',
            'pow': '幂运算',

            # 常量
            'pi': '圆周率',
            'e': '自然常数',
            'tau': '2π',
            'inf': '正无穷大',
            'nan': '非数字',

            # 三角函数
            'sin': '正弦函数',
            'cos': '余弦函数',
            'tan': '正切函数',
            'asin': '反正弦函数',
            'acos': '反余弦函数',
            'atan': '反正切函数',
            'atan2': '两参数反正切函数',

            # 双曲函数
            'sinh': '双曲正弦函数',
            'cosh': '双曲余弦函数',
            'tanh': '双曲正切函数',
            'asinh': '反双曲正弦函数',
            'acosh': '反双曲余弦函数',
            'atanh': '反双曲正切函数',

            # 对数函数
            'log': '自然对数',
            'log10': '以10为底的对数',
            'log2': '以2为底的对数',
            'ln': '自然对数（别名）',

            # 指数函数
            'exp': '指数函数',
            'sqrt': '平方根',

            # 其他函数
            'ceil': '向上取整',
            'floor': '向下取整',
            'factorial': '阶乘',
            'gcd': '最大公约数',
            'lcm': '最小公倍数',
            'degrees': '弧度转角度',
            'radians': '角度转弧度',
            'hypot': '计算斜边长度',
        }

        return {func: desc for func, desc in function_descriptions.items() if func in self._safe_math_functions}

    def _get_default_test_input(self) -> Dict[str, Any]:
        """获取默认测试输入"""
        return {
            "expression": "sin(pi/2) + cos(0) + sqrt(16)",
            "precision": 6
        }