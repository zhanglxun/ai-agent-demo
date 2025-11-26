"""
日期时间工具模块
提供丰富的日期时间查询和计算功能

功能特性：
1. 获取当前时间（支持不同时区）
2. 日期时间计算（加减天数、小时、分钟等）
3. 时间格式转换
4. 工作日/节假日计算
5. 时间戳转换
6. 定时器和倒计时功能
"""

from datetime import datetime, timedelta, timezone, tzinfo
from typing import Any, Dict, List, Optional, Union, Type
from dateutil import parser, relativedelta
from pytz import timezone as pytz_timezone
import pytz
from pydantic import BaseModel, Field, validator

from .base import BaseCustomTool, ToolResult
from ..utils.exceptions import ToolExecutionError


class DateTimeInput(BaseModel):
    """日期时间工具的输入参数模式"""

    operation: str = Field(..., description="操作类型: current_time, calculate, convert, format")
    timezone: str = Field("Asia/Shanghai", description="时区")
    date_input: Optional[str] = Field(None, description="输入日期时间字符串")
    format_string: Optional[str] = Field(None, description="日期时间格式字符串")
    delta_days: int = Field(0, description="天数变化")
    delta_hours: int = Field(0, description="小时变化")
    delta_minutes: int = Field(0, description="分钟变化")
    target_timezone: Optional[str] = Field(None, description="目标时区（用于时区转换）")

    @validator('operation')
    def validate_operation(cls, v):
        """验证操作类型"""
        allowed_operations = [
            'current_time', 'calculate', 'convert', 'format',
            'timestamp_to_datetime', 'datetime_to_timestamp',
            'weekday', 'is_weekend', 'is_workday',
            'age', 'days_until', 'format_duration'
        ]
        if v not in allowed_operations:
            raise ValueError(f"不支持的操作类型: {v}，支持的类型: {allowed_operations}")
        return v

    @validator('timezone')
    def validate_timezone(cls, v):
        """验证时区"""
        try:
            pytz_timezone(v)
        except Exception:
            raise ValueError(f"无效的时区: {v}")
        return v


class DateTimeTool(BaseCustomTool):
    """
    日期时间工具

    支持的功能：
    - 获取当前时间（支持多时区）
    - 日期时间计算（加减运算）
    - 时间格式转换和格式化
    - 时区转换
    - 工作日/周末判断
    - 时间戳转换
    - 时间间隔计算
    """

    name: str = "datetime"
    description: str = "日期时间查询、计算和格式化工具，支持多时区"
    category: str = "datetime"
    version: str = "2.0.0"
    author: str = "LangChain Agent Team"

    # Pydantic参数模式
    args_schema: Type[BaseModel] = DateTimeInput

    def __init__(self, **kwargs):
        """初始化日期时间工具"""
        # 常用时区列表
        self._common_timezones = {
            'Asia/Shanghai': '北京时间',
            'Asia/Tokyo': '东京时间',
            'America/New_York': '纽约时间',
            'America/Los_Angeles': '洛杉矶时间',
            'Europe/London': '伦敦时间',
            'Europe/Paris': '巴黎时间',
            'Australia/Sydney': '悉尼时间',
            'UTC': '协调世界时',
        }

        # 时间格式模板
        self._format_templates = {
            'full': '%Y年%m月%d日 %H:%M:%S %Z',
            'date': '%Y年%m月%d日',
            'time': '%H:%M:%S',
            'compact': '%Y-%m-%d %H:%M:%S',
            'iso': '%Y-%m-%dT%H:%M:%S%z',
            'us': '%m/%d/%Y %I:%M:%S %p',
            'european': '%d.%m.%Y %H:%M:%S',
        }

        # 中国节假日（简化版，实际应用中可以使用更完整的节假日数据）
        self._holidays = {
            '01-01': '元旦',
            '02-14': '情人节',
            '03-08': '妇女节',
            '05-01': '劳动节',
            '06-01': '儿童节',
            '10-01': '国庆节',
            '12-25': '圣诞节',
        }

        super().__init__(**kwargs)

    def _execute(self, **kwargs) -> ToolResult:
        """
        执行日期时间操作

        Args:
            **kwargs: 包含操作参数

        Returns:
            ToolResult: 操作结果
        """
        operation = kwargs.get('operation', 'current_time')
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')

        try:
            self.log_debug(f"开始执行日期时间操作: {operation}")

            # 根据操作类型执行不同的功能
            if operation == 'current_time':
                result = self._get_current_time(timezone_str)
            elif operation == 'calculate':
                result = self._calculate_datetime(**kwargs)
            elif operation == 'convert':
                result = self._convert_timezone(**kwargs)
            elif operation == 'format':
                result = self._format_datetime(**kwargs)
            elif operation == 'timestamp_to_datetime':
                result = self._timestamp_to_datetime(**kwargs)
            elif operation == 'datetime_to_timestamp':
                result = self._datetime_to_timestamp(**kwargs)
            elif operation == 'weekday':
                result = self._get_weekday(**kwargs)
            elif operation == 'is_weekend':
                result = self._is_weekend(**kwargs)
            elif operation == 'is_workday':
                result = self._is_workday(**kwargs)
            elif operation == 'age':
                result = self._calculate_age(**kwargs)
            elif operation == 'days_until':
                result = self._days_until(**kwargs)
            elif operation == 'format_duration':
                result = self._format_duration(**kwargs)
            else:
                raise ValueError(f"不支持的操作: {operation}")

            return ToolResult.success_result(
                data=result,
                message=f"日期时间操作完成: {operation}",
                metadata={
                    "operation": operation,
                    "timezone": timezone_str,
                    "result_type": type(result).__name__
                }
            )

        except Exception as e:
            error_msg = f"日期时间操作失败: {str(e)}"
            self.log_error(error_msg)
            return ToolResult.error_result(
                message=error_msg,
                error=e,
                metadata={"operation": operation}
            )

    def _get_current_time(self, timezone_str: str) -> Dict[str, Any]:
        """
        获取当前时间

        Args:
            timezone_str: 时区字符串

        Returns:
            Dict[str, Any]: 当前时间信息
        """
        try:
            tz = pytz_timezone(timezone_str)
            now = datetime.now(tz)

            return {
                'current_time': now.strftime('%Y-%m-%d %H:%M:%S'),
                'timezone': timezone_str,
                'timezone_name': self._common_timezones.get(timezone_str, timezone_str),
                'timestamp': int(now.timestamp()),
                'weekday': now.strftime('%A'),
                'weekday_number': now.weekday(),
                'is_weekend': now.weekday() >= 5,
                'date': now.strftime('%Y-%m-%d'),
                'time': now.strftime('%H:%M:%S'),
                'formatted': {
                    'full': now.strftime(self._format_templates['full']),
                    'compact': now.strftime(self._format_templates['compact']),
                    'iso': now.strftime(self._format_templates['iso']),
                }
            }
        except Exception as e:
            raise ToolExecutionError(f"获取当前时间失败: {str(e)}", tool_name=self.name)

    def _calculate_datetime(self, **kwargs) -> Dict[str, Any]:
        """
        计算日期时间

        Args:
            **kwargs: 计算参数

        Returns:
            Dict[str, Any]: 计算结果
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        date_input = kwargs.get('date_input')
        delta_days = kwargs.get('delta_days', 0)
        delta_hours = kwargs.get('delta_hours', 0)
        delta_minutes = kwargs.get('delta_minutes', 0)

        try:
            # 获取基准时间
            if date_input:
                base_dt = parser.parse(date_input)
                if base_dt.tzinfo is None:
                    base_dt = pytz_timezone(timezone_str).localize(base_dt)
            else:
                base_dt = datetime.now(pytz_timezone(timezone_str))

            # 计算时间差
            delta = timedelta(
                days=delta_days,
                hours=delta_hours,
                minutes=delta_minutes
            )
            result_dt = base_dt + delta

            return {
                'original_time': base_dt.strftime('%Y-%m-%d %H:%M:%S'),
                'calculated_time': result_dt.strftime('%Y-%m-%d %H:%M:%S'),
                'timezone': timezone_str,
                'delta': {
                    'days': delta_days,
                    'hours': delta_hours,
                    'minutes': delta_minutes,
                    'total_seconds': int(delta.total_seconds())
                },
                'difference': {
                    'days': (result_dt - base_dt).days,
                    'hours': int((result_dt - base_dt).total_seconds() // 3600),
                    'minutes': int((result_dt - base_dt).total_seconds() // 60)
                }
            }
        except Exception as e:
            raise ToolExecutionError(f"日期时间计算失败: {str(e)}", tool_name=self.name)

    def _convert_timezone(self, **kwargs) -> Dict[str, Any]:
        """
        转换时区

        Args:
            **kwargs: 转换参数

        Returns:
            Dict[str, Any]: 转换结果
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        target_timezone = kwargs.get('target_timezone')
        date_input = kwargs.get('date_input')

        if not target_timezone:
            raise ValueError("目标时区不能为空")

        try:
            # 获取源时间
            if date_input:
                source_dt = parser.parse(date_input)
                if source_dt.tzinfo is None:
                    source_dt = pytz_timezone(timezone_str).localize(source_dt)
            else:
                source_dt = datetime.now(pytz_timezone(timezone_str))

            # 转换时区
            target_tz = pytz_timezone(target_timezone)
            target_dt = source_dt.astimezone(target_tz)

            return {
                'source_time': source_dt.strftime('%Y-%m-%d %H:%M:%S'),
                'source_timezone': timezone_str,
                'target_time': target_dt.strftime('%Y-%m-%d %H:%M:%S'),
                'target_timezone': target_timezone,
                'timezone_offset': target_dt.strftime('%z'),
                'timezone_name': self._common_timezones.get(target_timezone, target_timezone),
                'is_dst': bool(target_dt.dst())
            }
        except Exception as e:
            raise ToolExecutionError(f"时区转换失败: {str(e)}", tool_name=self.name)

    def _format_datetime(self, **kwargs) -> Dict[str, Any]:
        """
        格式化日期时间

        Args:
            **kwargs: 格式化参数

        Returns:
            Dict[str, Any]: 格式化结果
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        date_input = kwargs.get('date_input')
        format_string = kwargs.get('format_string')

        try:
            # 获取时间对象
            if date_input:
                dt = parser.parse(date_input)
                if dt.tzinfo is None:
                    dt = pytz_timezone(timezone_str).localize(dt)
            else:
                dt = datetime.now(pytz_timezone(timezone_str))

            # 格式化时间
            formats = {}
            if format_string:
                try:
                    custom_format = dt.strftime(format_string)
                    formats['custom'] = custom_format
                except Exception as e:
                    self.log_warning(f"自定义格式化失败: {e}")

            # 添加预定义格式
            for name, fmt in self._format_templates.items():
                try:
                    formats[name] = dt.strftime(fmt)
                except Exception as e:
                    self.log_warning(f"格式 {name} 失败: {e}")

            return {
                'datetime': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'timezone': timezone_str,
                'formats': formats,
                'available_formats': list(self._format_templates.keys())
            }
        except Exception as e:
            raise ToolExecutionError(f"日期时间格式化失败: {str(e)}", tool_name=self.name)

    def _timestamp_to_datetime(self, **kwargs) -> Dict[str, Any]:
        """
        时间戳转日期时间

        Args:
            **kwargs: 转换参数

        Returns:
            Dict[str, Any]: 转换结果
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        date_input = kwargs.get('date_input')

        if not date_input:
            raise ValueError("时间戳不能为空")

        try:
            timestamp = float(date_input)
            dt = datetime.fromtimestamp(timestamp, pytz_timezone(timezone_str))

            return {
                'timestamp': timestamp,
                'datetime': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'timezone': timezone_str,
                'readable': dt.strftime('%Y年%m月%d日 %H时%M分%S秒')
            }
        except Exception as e:
            raise ToolExecutionError(f"时间戳转换失败: {str(e)}", tool_name=self.name)

    def _datetime_to_timestamp(self, **kwargs) -> Dict[str, Any]:
        """
        日期时间转时间戳

        Args:
            **kwargs: 转换参数

        Returns:
            Dict[str, Any]: 转换结果
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        date_input = kwargs.get('date_input')

        if not date_input:
            raise ValueError("日期时间不能为空")

        try:
            dt = parser.parse(date_input)
            if dt.tzinfo is None:
                dt = pytz_timezone(timezone_str).localize(dt)

            timestamp = int(dt.timestamp())

            return {
                'datetime': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'timestamp': timestamp,
                'timezone': timezone_str,
                'milliseconds': timestamp * 1000
            }
        except Exception as e:
            raise ToolExecutionError(f"日期时间转换失败: {str(e)}", tool_name=self.name)

    def _get_weekday(self, **kwargs) -> Dict[str, Any]:
        """
        获取星期信息

        Args:
            **kwargs: 查询参数

        Returns:
            Dict[str, Any]: 星期信息
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        date_input = kwargs.get('date_input')

        try:
            if date_input:
                dt = parser.parse(date_input)
                if dt.tzinfo is None:
                    dt = pytz_timezone(timezone_str).localize(dt)
            else:
                dt = datetime.now(pytz_timezone(timezone_str))

            weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            weekday_names = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']

            weekday_number = dt.weekday()
            weekday_en = weekdays[weekday_number]
            weekday_cn = weekday_names[weekday_number]

            return {
                'date': dt.strftime('%Y-%m-%d'),
                'weekday_number': weekday_number,
                'weekday_english': weekday_en,
                'weekday_chinese': weekday_cn,
                'is_weekend': weekday_number >= 5,
                'is_workday': weekday_number < 5
            }
        except Exception as e:
            raise ToolExecutionError(f"获取星期信息失败: {str(e)}", tool_name=self.name)

    def _is_weekend(self, **kwargs) -> Dict[str, Any]:
        """
        判断是否为周末

        Args:
            **kwargs: 判断参数

        Returns:
            Dict[str, Any]: 判断结果
        """
        weekday_info = self._get_weekday(**kwargs)
        return {
            'date': weekday_info['date'],
            'is_weekend': weekday_info['is_weekend'],
            'message': '是周末' if weekday_info['is_weekend'] else '不是周末'
        }

    def _is_workday(self, **kwargs) -> Dict[str, Any]:
        """
        判断是否为工作日

        Args:
            **kwargs: 判断参数

        Returns:
            Dict[str, Any]: 判断结果
        """
        weekday_info = self._get_weekday(**kwargs)
        return {
            'date': weekday_info['date'],
            'is_workday': weekday_info['is_workday'],
            'message': '是工作日' if weekday_info['is_workday'] else '不是工作日'
        }

    def _calculate_age(self, **kwargs) -> Dict[str, Any]:
        """
        计算年龄

        Args:
            **kwargs: 计算参数

        Returns:
            Dict[str, Any]: 计算结果
        """
        date_input = kwargs.get('date_input')
        if not date_input:
            raise ValueError("出生日期不能为空")

        try:
            birth_date = parser.parse(date_input)
            if birth_date.tzinfo is None:
                birth_date = birth_date.replace(tzinfo=timezone.utc)

            now = datetime.now(timezone.utc)

            # 计算年龄
            age = relativedelta.relativedelta(now, birth_date)

            return {
                'birth_date': birth_date.strftime('%Y-%m-%d'),
                'current_date': now.strftime('%Y-%m-%d'),
                'years': age.years,
                'months': age.months,
                'days': age.days,
                'total_days': (now - birth_date).days,
                'total_weeks': (now - birth_date).days // 7,
                'age_text': f"{age.years}岁{age.months}个月{age.days}天"
            }
        except Exception as e:
            raise ToolExecutionError(f"年龄计算失败: {str(e)}", tool_name=self.name)

    def _days_until(self, **kwargs) -> Dict[str, Any]:
        """
        计算距离指定日期的天数

        Args:
            **kwargs: 计算参数

        Returns:
            Dict[str, Any]: 计算结果
        """
        timezone_str = kwargs.get('timezone', 'Asia/Shanghai')
        date_input = kwargs.get('date_input')
        if not date_input:
            raise ValueError("目标日期不能为空")

        try:
            target_date = parser.parse(date_input)
            if target_date.tzinfo is None:
                target_date = pytz_timezone(timezone_str).localize(target_date)

            now = datetime.now(pytz_timezone(timezone_str))
            delta = target_date - now

            days = delta.days
            hours, remainder = divmod(delta.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)

            return {
                'current_date': now.strftime('%Y-%m-%d %H:%M:%S'),
                'target_date': target_date.strftime('%Y-%m-%d %H:%M:%S'),
                'days': days,
                'hours': hours,
                'minutes': minutes,
                'seconds': seconds,
                'total_hours': days * 24 + hours,
                'total_minutes': days * 24 * 60 + hours * 60 + minutes,
                'is_past': delta.total_seconds() < 0,
                'message': f"距离目标日期还有 {abs(days)} 天" if days >= 0 else f"目标日期已过去 {abs(days)} 天"
            }
        except Exception as e:
            raise ToolExecutionError(f"天数计算失败: {str(e)}", tool_name=self.name)

    def _format_duration(self, **kwargs) -> Dict[str, Any]:
        """
        格式化时间间隔

        Args:
            **kwargs: 格式化参数

        Returns:
            Dict[str, Any]: 格式化结果
        """
        # 这里可以从参数中解析秒数，简化处理
        total_seconds = kwargs.get('total_seconds', 0)
        if isinstance(total_seconds, str):
            try:
                total_seconds = float(total_seconds)
            except ValueError:
                raise ValueError("无效的秒数")

        try:
            # 计算各个时间单位
            days = int(total_seconds // 86400)
            remaining_seconds = total_seconds % 86400

            hours = int(remaining_seconds // 3600)
            remaining_seconds = remaining_seconds % 3600

            minutes = int(remaining_seconds // 60)
            seconds = int(remaining_seconds % 60)

            return {
                'total_seconds': int(total_seconds),
                'days': days,
                'hours': hours,
                'minutes': minutes,
                'seconds': seconds,
                'formatted': {
                    'compact': f"{days}天 {hours:02d}:{minutes:02d}:{seconds:02d}",
                    'verbose': f"{days}天 {hours}小时 {minutes}分钟 {seconds}秒",
                    'hhmmss': f"{hours:02d}:{minutes:02d}:{seconds:02d}",
                    'human_readable': self._format_duration_human_readable(days, hours, minutes, seconds)
                }
            }
        except Exception as e:
            raise ToolExecutionError(f"时间间隔格式化失败: {str(e)}", tool_name=self.name)

    def _format_duration_human_readable(self, days: int, hours: int, minutes: int, seconds: int) -> str:
        """生成人类可读的时间间隔格式"""
        parts = []

        if days > 0:
            parts.append(f"{days}天")
        if hours > 0:
            parts.append(f"{hours}小时")
        if minutes > 0:
            parts.append(f"{minutes}分钟")
        if seconds > 0 or not parts:  # 如果其他都是0，至少显示秒数
            parts.append(f"{seconds}秒")

        return "".join(parts)

    def get_available_timezones(self) -> Dict[str, str]:
        """获取可用时区列表"""
        return self._common_timezones.copy()

    def get_format_templates(self) -> Dict[str, str]:
        """获取时间格式模板"""
        return self._format_templates.copy()

    def _get_default_test_input(self) -> Dict[str, Any]:
        """获取默认测试输入"""
        return {
            "operation": "current_time",
            "timezone": "Asia/Shanghai"
        }