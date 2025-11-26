"""
天气工具模块
提供天气信息查询和预报功能

功能特性：
1. 全球城市天气查询
2. 多日天气预报
3. 天气数据缓存
4. 支持多种天气服务提供商
5. 天气数据分析
6. 异常天气预警
"""

import asyncio
import aiohttp
import os
import time
from typing import Any, Dict, List, Optional, Union, Type
from datetime import datetime, timedelta
from pydantic import BaseModel, Field, validator
from dataclasses import dataclass

from .base import BaseCustomTool, ToolResult
from ..utils.exceptions import ToolExecutionError, NetworkError


class WeatherInput(BaseModel):
    """天气工具的输入参数模式"""

    operation: str = Field(..., description="操作类型: current, forecast, history")
    location: str = Field(..., description="查询地点（城市名或坐标）")
    provider: str = Field("mock", description="天气提供商: mock, openweathermap, weatherapi")
    days: int = Field(1, description="预报天数", ge=1, le=10)
    units: str = Field("metric", description="单位系统: metric, imperial, kelvin")
    language: str = Field("zh", description="语言")

    @validator('operation')
    def validate_operation(cls, v):
        """验证操作类型"""
        allowed_operations = ['current', 'forecast', 'history']
        if v not in allowed_operations:
            raise ValueError(f"不支持的操作类型: {v}，支持的类型: {allowed_operations}")
        return v

    @validator('provider')
    def validate_provider(cls, v):
        """验证天气提供商"""
        allowed_providers = ['mock', 'openweathermap', 'weatherapi', 'accuweather']
        if v not in allowed_providers:
            raise ValueError(f"不支持的天气提供商: {v}，支持的提供商: {allowed_providers}")
        return v

    @validator('units')
    def validate_units(cls, v):
        """验证单位系统"""
        allowed_units = ['metric', 'imperial', 'kelvin']
        if v not in allowed_units:
            raise ValueError(f"不支持的单位系统: {v}，支持的单位: {allowed_units}")
        return v


@dataclass
class WeatherData:
    """天气数据类"""
    location: str
    temperature: float
    feels_like: float
    humidity: int
    pressure: float
    wind_speed: float
    wind_direction: int
    visibility: float
    uv_index: Optional[float]
    weather_condition: str
    description: str
    icon: str
    timestamp: datetime
    provider: str


class WeatherTool(BaseCustomTool):
    """
    天气工具

    支持的天气提供商：
    - Mock: 模拟天气数据（用于测试）
    - OpenWeatherMap: 开放天气地图API
    - WeatherAPI: WeatherAPI服务
    - AccuWeather: AccuWeather服务

    功能：
    - 当前天气查询
    - 多日天气预报
    - 天气历史数据
    - 天气数据分析
    """

    name: str = "weather"
    description: str = "天气查询工具，支持全球城市天气信息和多日预报"
    category: str = "weather"
    version: str = "2.0.0"
    author: str = "LangChain Agent Team"
    async_enabled: bool = True

    # Pydantic参数模式
    args_schema: Type[BaseModel] = WeatherInput

    def __init__(self, **kwargs):
        """初始化天气工具"""
        # 天气提供商配置
        self._provider_configs = {
            'mock': {
                'name': 'Mock Weather Provider',
                'description': '模拟天气数据提供商，用于测试',
                'requires_api_key': False
            },
            'openweathermap': {
                'name': 'OpenWeatherMap',
                'base_url': 'https://api.openweathermap.org/data/2.5',
                'description': '全球天气数据服务',
                'requires_api_key': True,
                'api_key_env': 'OPENWEATHER_API_KEY'
            },
            'weatherapi': {
                'name': 'WeatherAPI',
                'base_url': 'https://api.weatherapi.com/v1',
                'description': '实时天气和预报服务',
                'requires_api_key': True,
                'api_key_env': 'WEATHERAPI_KEY'
            },
            'accuweather': {
                'name': 'AccuWeather',
                'base_url': 'https://dataservice.accuweather.com',
                'description': '专业天气预报服务',
                'requires_api_key': True,
                'api_key_env': 'ACCUWEATHER_API_KEY'
            }
        }

        # 天气数据缓存
        self._weather_cache: Dict[str, Dict[str, Any]] = {}
        self._cache_timeout = 1800  # 30分钟缓存

        # 城市坐标映射（简化版）
        self._city_coordinates = {
            '北京': {'lat': 39.9042, 'lon': 116.4074},
            '上海': {'lat': 31.2304, 'lon': 121.4737},
            '广州': {'lat': 23.1291, 'lon': 113.2644},
            '深圳': {'lat': 22.5431, 'lon': 114.0579},
            '杭州': {'lat': 30.2741, 'lon': 120.1551},
            '成都': {'lat': 30.5728, 'lon': 104.0668},
            '武汉': {'lat': 30.5928, 'lon': 114.3055},
            '西安': {'lat': 34.3416, 'lon': 108.9398},
            '南京': {'lat': 32.0603, 'lon': 118.7969},
            '重庆': {'lat': 29.4316, 'lon': 106.9123},
            'New York': {'lat': 40.7128, 'lon': -74.0060},
            'London': {'lat': 51.5074, 'lon': -0.1278},
            'Tokyo': {'lat': 35.6762, 'lon': 139.6503},
            'Paris': {'lat': 48.8566, 'lon': 2.3522},
            'Sydney': {'lat': -33.8688, 'lon': 151.2093}
        }

        # 天气条件映射
        self._weather_conditions = {
            'clear': '晴朗',
            'clouds': '多云',
            'rain': '雨',
            'drizzle': '小雨',
            'thunderstorm': '雷暴',
            'snow': '雪',
            'mist': '薄雾',
            'fog': '雾',
            'haze': '霾',
            'dust': '沙尘',
            'sand': '沙暴',
            'ash': '火山灰',
            'squall': '飑',
            'tornado': '龙卷风'
        }

        super().__init__(**kwargs)

    def _execute(self, **kwargs) -> ToolResult:
        """
        执行天气查询（同步版本）

        Args:
            **kwargs: 查询参数

        Returns:
            ToolResult: 查询结果
        """
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(self._execute_async(**kwargs))
            return result
        finally:
            loop.close()

    async def _execute_async(self, **kwargs) -> ToolResult:
        """
        执行天气查询（异步版本）

        Args:
            **kwargs: 查询参数

        Returns:
            ToolResult: 查询结果
        """
        operation = kwargs.get('operation', 'current')
        location = kwargs.get('location', '')
        provider = kwargs.get('provider', 'mock')
        days = kwargs.get('days', 1)
        units = kwargs.get('units', 'metric')
        language = kwargs.get('language', 'zh')

        try:
            self.log_debug(f"开始天气查询: {location}, 操作: {operation}, 提供商: {provider}")

            # 检查缓存
            cache_key = self._generate_cache_key(operation, location, provider, units)
            cached_data = self._get_from_cache(cache_key)
            if cached_data:
                self.log_info(f"使用缓存的天气数据: {location}")
                return self._format_weather_result(cached_data, operation, location, provider, from_cache=True)

            # 获取天气数据
            weather_data = await self._fetch_weather_data(
                operation, location, provider, days, units, language
            )

            # 缓存结果
            self._add_to_cache(cache_key, weather_data)

            return self._format_weather_result(weather_data, operation, location, provider)

        except Exception as e:
            error_msg = f"天气查询失败: {str(e)}"
            self.log_error(error_msg)
            return ToolResult.error_result(
                message=error_msg,
                error=e,
                metadata={"location": location, "provider": provider}
            )

    async def _fetch_weather_data(
        self,
        operation: str,
        location: str,
        provider: str,
        days: int,
        units: str,
        language: str
    ) -> Dict[str, Any]:
        """获取天气数据"""
        if provider not in self._provider_configs:
            raise ValueError(f"不支持的天气提供商: {provider}")

        if provider == 'mock':
            return self._generate_mock_weather_data(location, operation, days)
        else:
            return await self._fetch_real_weather_data(operation, location, provider, days, units, language)

    def _generate_mock_weather_data(self, location: str, operation: str, days: int) -> Dict[str, Any]:
        """生成模拟天气数据"""
        import random

        # 模拟当前天气
        current_weather = WeatherData(
            location=location,
            temperature=random.uniform(15, 30),
            feels_like=random.uniform(13, 32),
            humidity=random.randint(40, 80),
            pressure=random.uniform(1000, 1020),
            wind_speed=random.uniform(0, 15),
            wind_direction=random.randint(0, 360),
            visibility=random.uniform(5, 20),
            uv_index=random.uniform(0, 10),
            weather_condition=random.choice(list(self._weather_conditions.keys())),
            description="模拟天气数据",
            icon="01d",
            timestamp=datetime.now(),
            provider="mock"
        )

        result = {
            'location': location,
            'current': current_weather,
            'provider': 'mock',
            'timestamp': datetime.now().isoformat()
        }

        # 如果需要预报数据
        if operation == 'forecast' and days > 1:
            forecast_data = []
            for i in range(1, days + 1):
                forecast_date = datetime.now() + timedelta(days=i)
                forecast_weather = WeatherData(
                    location=location,
                    temperature=random.uniform(15, 30),
                    feels_like=random.uniform(13, 32),
                    humidity=random.randint(40, 80),
                    pressure=random.uniform(1000, 1020),
                    wind_speed=random.uniform(0, 15),
                    wind_direction=random.randint(0, 360),
                    visibility=random.uniform(5, 20),
                    uv_index=random.uniform(0, 10),
                    weather_condition=random.choice(list(self._weather_conditions.keys())),
                    description=f"第{i}天预报",
                    icon="01d",
                    timestamp=forecast_date,
                    provider="mock"
                )
                forecast_data.append(forecast_weather)

            result['forecast'] = forecast_data

        return result

    async def _fetch_real_weather_data(
        self,
        operation: str,
        location: str,
        provider: str,
        days: int,
        units: str,
        language: str
    ) -> Dict[str, Any]:
        """获取真实天气数据"""
        config = self._provider_configs[provider]

        # 检查API密钥
        if config['requires_api_key']:
            api_key = os.getenv(config['api_key_env'])
            if not api_key:
                raise ToolExecutionError(
                    f"缺少{provider}的API密钥，请设置环境变量: {config['api_key_env']}",
                    tool_name=self.name
                )

        # 获取坐标
        coordinates = self._get_coordinates(location)

        # 根据提供商获取数据
        if provider == 'openweathermap':
            return await self._fetch_openweathermap_data(operation, coordinates, days, units, language, api_key)
        elif provider == 'weatherapi':
            return await self._fetch_weatherapi_data(operation, coordinates, days, units, language, api_key)
        else:
            raise NotImplementedError(f"提供商 {provider} 尚未实现")

    async def _fetch_openweathermap_data(
        self,
        operation: str,
        coordinates: Dict[str, float],
        days: int,
        units: str,
        language: str,
        api_key: str
    ) -> Dict[str, Any]:
        """获取OpenWeatherMap数据"""
        base_url = self._provider_configs['openweathermap']['base_url']

        async with aiohttp.ClientSession() as session:
            # 获取当前天气
            current_url = f"{base_url}/weather"
            current_params = {
                'lat': coordinates['lat'],
                'lon': coordinates['lon'],
                'appid': api_key,
                'units': units,
                'lang': language
            }

            async with session.get(current_url, params=current_params) as response:
                if response.status != 200:
                    raise NetworkError(f"OpenWeatherMap API请求失败: {response.status}")
                current_data = await response.json()

            # 转换数据格式
            current_weather = self._convert_openweathermap_current(current_data)

            result = {
                'location': current_weather.location,
                'current': current_weather,
                'provider': 'openweathermap',
                'timestamp': datetime.now().isoformat()
            }

            # 如果需要预报数据
            if operation == 'forecast' and days > 1:
                forecast_url = f"{base_url}/forecast"
                forecast_params = current_params.copy()
                forecast_params['cnt'] = days * 8  # 每天8个时段（3小时间隔）

                async with session.get(forecast_url, params=forecast_params) as response:
                    if response.status != 200:
                        raise NetworkError(f"OpenWeatherMap预报API请求失败: {response.status}")
                    forecast_data = await response.json()

                result['forecast'] = self._convert_openweathermap_forecast(forecast_data)

            return result

    async def _fetch_weatherapi_data(
        self,
        operation: str,
        coordinates: Dict[str, float],
        days: int,
        units: str,
        language: str,
        api_key: str
    ) -> Dict[str, Any]:
        """获取WeatherAPI数据"""
        base_url = self._provider_configs['weatherapi']['base_url']

        async with aiohttp.ClientSession() as session:
            # 获取当前天气
            current_url = f"{base_url}/current.json"
            current_params = {
                'key': api_key,
                'q': f"{coordinates['lat']},{coordinates['lon']}",
                'lang': language,
                'aqi': 'no'
            }

            async with session.get(current_url, params=current_params) as response:
                if response.status != 200:
                    raise NetworkError(f"WeatherAPI请求失败: {response.status}")
                current_data = await response.json()

            current_weather = self._convert_weatherapi_current(current_data)

            result = {
                'location': current_weather.location,
                'current': current_weather,
                'provider': 'weatherapi',
                'timestamp': datetime.now().isoformat()
            }

            # 如果需要预报数据
            if operation == 'forecast' and days > 1:
                forecast_url = f"{base_url}/forecast.json"
                forecast_params = {
                    'key': api_key,
                    'q': f"{coordinates['lat']},{coordinates['lon']}",
                    'days': min(days, 10),  # WeatherAPI最多10天
                    'lang': language,
                    'aqi': 'no'
                }

                async with session.get(forecast_url, params=forecast_params) as response:
                    if response.status != 200:
                        raise NetworkError(f"WeatherAPI预报请求失败: {response.status}")
                    forecast_data = await response.json()

                result['forecast'] = self._convert_weatherapi_forecast(forecast_data)

            return result

    def _get_coordinates(self, location: str) -> Dict[str, float]:
        """获取地点坐标"""
        # 检查是否在预设城市中
        if location in self._city_coordinates:
            return self._city_coordinates[location]

        # 检查是否已经是坐标格式
        import re
        coord_pattern = r'^(-?\d+\.?\d*),\s*(-?\d+\.?\d*)$'
        match = re.match(coord_pattern, location)
        if match:
            return {'lat': float(match.group(1)), 'lon': float(match.group(2))}

        # 简化处理：返回北京坐标作为默认值
        self.log_warning(f"未知地点 {location}，使用北京坐标")
        return self._city_coordinates['北京']

    def _convert_openweathermap_current(self, data: Dict[str, Any]) -> WeatherData:
        """转换OpenWeatherMap当前天气数据"""
        main = data.get('main', {})
        weather = data.get('weather', [{}])[0]
        wind = data.get('wind', {})
        sys = data.get('sys', {})

        return WeatherData(
            location=data.get('name', 'Unknown'),
            temperature=main.get('temp', 0),
            feels_like=main.get('feels_like', 0),
            humidity=main.get('humidity', 0),
            pressure=main.get('pressure', 0),
            wind_speed=wind.get('speed', 0),
            wind_direction=wind.get('deg', 0),
            visibility=data.get('visibility', 0) / 1000,  # 转换为公里
            uv_index=None,  # OpenWeatherMap需要额外API调用
            weather_condition=weather.get('main', '').lower(),
            description=weather.get('description', ''),
            icon=weather.get('icon', ''),
            timestamp=datetime.fromtimestamp(data.get('dt', 0)),
            provider='openweathermap'
        )

    def _convert_openweathermap_forecast(self, data: Dict[str, Any]) -> List[WeatherData]:
        """转换OpenWeatherMap预报数据"""
        forecast_list = data.get('list', [])
        result = []

        for item in forecast_list:
            main = item.get('main', {})
            weather = item.get('weather', [{}])[0]
            wind = item.get('wind', {})

            forecast_weather = WeatherData(
                location=data.get('city', {}).get('name', 'Unknown'),
                temperature=main.get('temp', 0),
                feels_like=main.get('feels_like', 0),
                humidity=main.get('humidity', 0),
                pressure=main.get('pressure', 0),
                wind_speed=wind.get('speed', 0),
                wind_direction=wind.get('deg', 0),
                visibility=item.get('visibility', 0) / 1000,
                uv_index=None,
                weather_condition=weather.get('main', '').lower(),
                description=weather.get('description', ''),
                icon=weather.get('icon', ''),
                timestamp=datetime.fromtimestamp(item.get('dt', 0)),
                provider='openweathermap'
            )
            result.append(forecast_weather)

        return result

    def _convert_weatherapi_current(self, data: Dict[str, Any]) -> WeatherData:
        """转换WeatherAPI当前天气数据"""
        location = data.get('location', {})
        current = data.get('current', {})

        return WeatherData(
            location=location.get('name', 'Unknown'),
            temperature=current.get('temp_c', 0),
            feels_like=current.get('feelslike_c', 0),
            humidity=current.get('humidity', 0),
            pressure=current.get('pressure_mb', 0),
            wind_speed=current.get('wind_kph', 0) / 3.6,  # 转换为m/s
            wind_direction=current.get('wind_degree', 0),
            visibility=current.get('vis_km', 0),
            uv_index=current.get('uv', 0),
            weather_condition=current.get('condition', {}).get('text', '').lower(),
            description=current.get('condition', {}).get('text', ''),
            icon=current.get('condition', {}).get('icon', ''),
            timestamp=datetime.now(),
            provider='weatherapi'
        )

    def _convert_weatherapi_forecast(self, data: Dict[str, Any]) -> List[WeatherData]:
        """转换WeatherAPI预报数据"""
        forecast_data = data.get('forecast', {}).get('forecastday', [])
        location = data.get('location', {}).get('name', 'Unknown')
        result = []

        for day in forecast_data:
            day_data = day.get('day', {})
            date_str = day.get('date', '')

            forecast_weather = WeatherData(
                location=location,
                temperature=day_data.get('avgtemp_c', 0),
                feels_like=day_data.get('avgtemp_c', 0),  # WeatherAPI没有体感温度的日均值
                humidity=day_data.get('avghumidity', 0),
                pressure=day_data.get('avgpressure_mb', 0),
                wind_speed=day_data.get('maxwind_kph', 0) / 3.6,  # 转换为m/s
                wind_direction=0,  # WeatherAPI预报中没有风向数据
                visibility=day_data.get('avgvis_km', 0),
                uv_index=day_data.get('uv', 0),
                weather_condition=day_data.get('condition', {}).get('text', '').lower(),
                description=day_data.get('condition', {}).get('text', ''),
                icon=day_data.get('condition', {}).get('icon', ''),
                timestamp=datetime.fromisoformat(date_str),
                provider='weatherapi'
            )
            result.append(forecast_weather)

        return result

    def _format_weather_result(
        self,
        weather_data: Dict[str, Any],
        operation: str,
        location: str,
        provider: str,
        from_cache: bool = False
    ) -> ToolResult:
        """格式化天气结果"""
        current = weather_data.get('current')
        if not current:
            raise ToolExecutionError("天气数据格式错误", tool_name=self.name)

        # 格式化当前天气
        formatted_current = {
            'location': current.location,
            'temperature': round(current.temperature, 1),
            'feels_like': round(current.feels_like, 1),
            'humidity': current.humidity,
            'pressure': round(current.pressure, 1),
            'wind_speed': round(current.wind_speed, 1),
            'wind_direction': current.wind_direction,
            'visibility': round(current.visibility, 1),
            'uv_index': current.uv_index,
            'condition': self._translate_weather_condition(current.weather_condition),
            'description': current.description,
            'timestamp': current.timestamp.isoformat(),
        }

        result_data = {
            'location': location,
            'provider': provider,
            'operation': operation,
            'current': formatted_current,
            'timestamp': weather_data.get('timestamp', datetime.now().isoformat()),
            'from_cache': from_cache
        }

        # 格式化预报数据
        if 'forecast' in weather_data:
            forecast_list = []
            for forecast in weather_data['forecast']:
                formatted_forecast = {
                    'date': forecast.timestamp.strftime('%Y-%m-%d'),
                    'temperature': round(forecast.temperature, 1),
                    'condition': self._translate_weather_condition(forecast.weather_condition),
                    'description': forecast.description,
                    'humidity': forecast.humidity,
                    'wind_speed': round(forecast.wind_speed, 1),
                }
                forecast_list.append(formatted_forecast)

            result_data['forecast'] = forecast_list

        # 添加天气分析和建议
        analysis = self._analyze_weather(current)
        result_data['analysis'] = analysis

        return ToolResult.success_result(
            data=result_data,
            message=f"{location}天气查询完成",
            metadata={
                'location': location,
                'provider': provider,
                'operation': operation,
                'from_cache': from_cache,
                'data_points': 1 + len(weather_data.get('forecast', []))
            }
        )

    def _translate_weather_condition(self, condition: str) -> str:
        """翻译天气条件"""
        return self._weather_conditions.get(condition.lower(), condition)

    def _analyze_weather(self, weather: WeatherData) -> Dict[str, Any]:
        """分析天气数据并提供建议"""
        analysis = {
            'comfort_level': self._calculate_comfort_level(weather),
            'clothing_suggestion': self._get_clothing_suggestion(weather),
            'activity_suggestion': self._get_activity_suggestion(weather),
            'health_advice': self._get_health_advice(weather),
            'warnings': self._check_weather_warnings(weather)
        }

        return analysis

    def _calculate_comfort_level(self, weather: WeatherData) -> str:
        """计算舒适度等级"""
        temp = weather.temperature
        humidity = weather.humidity
        wind_speed = weather.wind_speed

        # 简化的舒适度计算
        if 18 <= temp <= 26 and 40 <= humidity <= 60 and wind_speed < 3:
            return "非常舒适"
        elif 15 <= temp <= 28 and 30 <= humidity <= 70 and wind_speed < 5:
            return "舒适"
        elif 10 <= temp <= 32 and 20 <= humidity <= 80 and wind_speed < 8:
            return "一般"
        else:
            return "不舒适"

    def _get_clothing_suggestion(self, weather: WeatherData) -> str:
        """获取穿衣建议"""
        temp = weather.temperature

        if temp >= 28:
            return "建议穿短袖、短裤等夏季服装"
        elif 22 <= temp < 28:
            return "建议穿长袖、薄外套"
        elif 15 <= temp < 22:
            return "建议穿外套、长裤"
        elif 8 <= temp < 15:
            return "建议穿厚外套、长裤"
        else:
            return "建议穿羽绒服、保暖内衣"

    def _get_activity_suggestion(self, weather: WeatherData) -> str:
        """获取活动建议"""
        condition = weather.weather_condition
        wind_speed = weather.wind_speed

        if condition in ['clear', 'clouds'] and wind_speed < 5:
            return "适合户外活动"
        elif condition in ['rain', 'drizzle']:
            return "适合室内活动，如需外出请带伞"
        elif condition in ['thunderstorm', 'snow']:
            return "建议避免户外活动"
        elif wind_speed >= 8:
            return "风力较大，不建议长时间户外活动"
        else:
            return "可以进行一般户外活动"

    def _get_health_advice(self, weather: WeatherData) -> List[str]:
        """获取健康建议"""
        advice = []
        temp = weather.temperature
        humidity = weather.humidity

        if temp > 30:
            advice.append("高温天气，注意防暑降温")
        elif temp < 5:
            advice.append("低温天气，注意保暖")

        if humidity > 70:
            advice.append("湿度较高，注意通风防潮")
        elif humidity < 30:
            advice.append("空气干燥，注意补水")

        if weather.uv_index and weather.uv_index > 7:
            advice.append("紫外线较强，注意防晒")

        return advice

    def _check_weather_warnings(self, weather: WeatherData) -> List[str]:
        """检查天气预警"""
        warnings = []

        if weather.temperature > 35:
            warnings.append("高温预警")
        elif weather.temperature < -10:
            warnings.append("低温预警")

        if weather.wind_speed > 15:
            warnings.append("大风预警")

        if weather.weather_condition == 'thunderstorm':
            warnings.append("雷暴预警")
        elif weather.weather_condition == 'snow':
            warnings.append("降雪预警")

        return warnings

    def _generate_cache_key(self, operation: str, location: str, provider: str, units: str) -> str:
        """生成缓存键"""
        return f"{operation}|{location}|{provider}|{units}"

    def _get_from_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """从缓存获取数据"""
        import time

        if cache_key in self._weather_cache:
            cached_data, cache_time = self._weather_cache[cache_key]
            if time.time() - cache_time < self._cache_timeout:
                return cached_data
            else:
                del self._weather_cache[cache_key]

        return None

    def _add_to_cache(self, cache_key: str, data: Dict[str, Any]):
        """添加数据到缓存"""
        import time
        self._weather_cache[cache_key] = (data, time.time())

        # 限制缓存大小
        if len(self._weather_cache) > 50:
            oldest_key = min(self._weather_cache.keys(), key=lambda k: self._weather_cache[k][1])
            del self._weather_cache[oldest_key]

    def get_supported_providers(self) -> Dict[str, str]:
        """获取支持的天气提供商"""
        return {
            provider: config['name']
            for provider, config in self._provider_configs.items()
        }

    def get_supported_cities(self) -> List[str]:
        """获取支持的城市列表"""
        return list(self._city_coordinates.keys())

    def _get_default_test_input(self) -> Dict[str, Any]:
        """获取默认测试输入"""
        return {
            "operation": "current",
            "location": "北京",
            "provider": "mock"
        }