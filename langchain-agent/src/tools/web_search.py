"""
网络搜索工具模块
提供多种搜索引擎的访问能力

功能特性：
1. 支持多种搜索引擎（DuckDuckGo、Google、Bing等）
2. 搜索结果处理和格式化
3. 搜索历史记录
4. 自定义搜索参数
5. 结果缓存机制
6. 搜索结果质量评估
"""

import asyncio
import aiohttp
from typing import Any, Dict, List, Optional, Union, Type
from dataclasses import dataclass
from urllib.parse import urlencode, quote_plus
import json
from pydantic import BaseModel, Field, validator

from .base import BaseCustomTool, ToolResult
from ..utils.exceptions import ToolExecutionError, NetworkError


class SearchInput(BaseModel):
    """网络搜索工具的输入参数模式"""

    query: str = Field(..., description="搜索查询词")
    provider: str = Field("duckduckgo", description="搜索提供商: duckduckgo, google, bing")
    max_results: int = Field(10, description="最大结果数量", ge=1, le=50)
    language: str = Field("zh-cn", description="搜索语言")
    region: str = Field("CN", description="搜索地区")
    safe_search: str = Field("moderate", description="安全搜索级别: off, moderate, strict")
    time_range: Optional[str] = Field(None, description="时间范围: d, w, m, y")
    result_type: str = Field("web", description="结果类型: web, news, images, videos")

    @validator('provider')
    def validate_provider(cls, v):
        """验证搜索提供商"""
        allowed_providers = ['duckduckgo', 'google', 'bing', 'searx']
        if v not in allowed_providers:
            raise ValueError(f"不支持的搜索提供商: {v}，支持的提供商: {allowed_providers}")
        return v

    @validator('safe_search')
    def validate_safe_search(cls, v):
        """验证安全搜索级别"""
        allowed_levels = ['off', 'moderate', 'strict']
        if v not in allowed_levels:
            raise ValueError(f"不支持的安全搜索级别: {v}，支持的级别: {allowed_levels}")
        return v

    @validator('time_range')
    def validate_time_range(cls, v):
        """验证时间范围"""
        if v is not None:
            allowed_ranges = ['d', 'w', 'm', 'y']  # day, week, month, year
            if v not in allowed_ranges:
                raise ValueError(f"不支持的时间范围: {v}，支持的范围: {allowed_ranges}")
        return v


@dataclass
class SearchResult:
    """搜索结果数据类"""
    title: str
    url: str
    snippet: str
    position: int
    domain: str
    cache_time: Optional[float] = None


class WebSearchTool(BaseCustomTool):
    """
    网络搜索工具

    支持的搜索引擎：
    - DuckDuckGo: 隐私友好的搜索引擎
    - Google: 全球最大的搜索引擎
    - Bing: 微软搜索引擎
    - Searx: 开源元搜索引擎

    特性：
    - 异步搜索支持
    - 结果缓存
    - 搜索历史
    - 结果质量评估
    """

    name: str = "web_search"
    description: str = "网络搜索工具，支持多种搜索引擎和结果过滤"
    category: str = "search"
    version: str = "2.0.0"
    author: str = "LangChain Agent Team"
    async_enabled: bool = True

    # Pydantic参数模式
    args_schema: Type[BaseModel] = SearchInput

    def __init__(self, **kwargs):
        """初始化网络搜索工具"""
        # 搜索提供商配置
        self._provider_configs = {
            'duckduckgo': {
                'name': 'DuckDuckGo',
                'base_url': 'https://html.duckduckgo.com/html/',
                'params': {
                    'kl': 'zh-cn',
                    'safe': 'moderate'
                },
                'headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            },
            'google': {
                'name': 'Google',
                'base_url': 'https://www.google.com/search',
                'params': {
                    'hl': 'zh-cn',
                    'gl': 'cn',
                    'safe': 'active'
                },
                'headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            },
            'bing': {
                'name': 'Bing',
                'base_url': 'https://www.bing.com/search',
                'params': {
                    'cc': 'zh-CN',
                    'setlang': 'zh-CN',
                    'safe': 'moderate'
                },
                'headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            },
            'searx': {
                'name': 'SearX',
                'base_url': 'https://searx.be',
                'params': {
                    'language': 'zh-CN',
                    'safesearch': 'moderate'
                },
                'headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            }
        }

        # 搜索缓存
        self._search_cache: Dict[str, List[SearchResult]] = {}
        self._cache_timeout = 3600  # 1小时缓存

        # 搜索历史
        self._search_history: List[Dict[str, Any]] = []
        self._max_history = 100

        super().__init__(**kwargs)

    def _execute(self, **kwargs) -> ToolResult:
        """
        执行网络搜索（同步版本）

        Args:
            **kwargs: 搜索参数

        Returns:
            ToolResult: 搜索结果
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
        执行网络搜索（异步版本）

        Args:
            **kwargs: 搜索参数

        Returns:
            ToolResult: 搜索结果
        """
        query = kwargs.get('query', '')
        provider = kwargs.get('provider', 'duckduckgo')
        max_results = kwargs.get('max_results', 10)
        language = kwargs.get('language', 'zh-cn')
        region = kwargs.get('region', 'CN')
        safe_search = kwargs.get('safe_search', 'moderate')
        time_range = kwargs.get('time_range')
        result_type = kwargs.get('result_type', 'web')

        try:
            self.log_debug(f"开始网络搜索: {query}, 提供商: {provider}")

            # 检查缓存
            cache_key = self._generate_cache_key(query, provider, language, region, time_range)
            cached_results = self._get_from_cache(cache_key)
            if cached_results:
                self.log_info(f"使用缓存结果: {query}")
                return self._format_search_results(cached_results, query, provider, from_cache=True)

            # 执行搜索
            search_results = await self._perform_search(
                query, provider, max_results, language, region, safe_search, time_range, result_type
            )

            # 缓存结果
            self._add_to_cache(cache_key, search_results)

            # 添加到历史
            self._add_to_history(query, provider, len(search_results))

            return self._format_search_results(search_results, query, provider)

        except Exception as e:
            error_msg = f"网络搜索失败: {str(e)}"
            self.log_error(error_msg)
            return ToolResult.error_result(
                message=error_msg,
                error=e,
                metadata={"query": query, "provider": provider}
            )

    async def _perform_search(
        self,
        query: str,
        provider: str,
        max_results: int,
        language: str,
        region: str,
        safe_search: str,
        time_range: Optional[str],
        result_type: str
    ) -> List[SearchResult]:
        """执行搜索请求"""
        if provider not in self._provider_configs:
            raise ValueError(f"不支持的搜索提供商: {provider}")

        config = self._provider_configs[provider]

        # 构建搜索参数
        params = config['params'].copy()
        params.update({
            'q': query,
            'num': max_results,
            'hl': language,
            'gl': region
        })

        if safe_search != 'moderate':
            safe_search_map = {'off': 'off', 'strict': 'strict', 'moderate': 'moderate'}
            if provider == 'duckduckgo':
                params['safe'] = safe_search_map.get(safe_search, 'moderate')
            elif provider == 'google':
                params['safe'] = 'off' if safe_search == 'off' else 'active'
            elif provider == 'bing':
                params['safe'] = safe_search_map.get(safe_search, 'moderate')

        if time_range:
            time_params = {'d': 'd', 'w': 'w', 'm': 'm', 'y': 'y'}
            if provider == 'google':
                params['tbs'] = f"qdr:{time_range}"
            elif provider == 'bing':
                params['filters'] = f"usage:{time_range}"

        # 发送搜索请求
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            url = config['base_url']
            headers = config['headers'].copy()

            self.log_debug(f"发送搜索请求: {url}, 参数: {params}")

            try:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status != 200:
                        raise NetworkError(
                            f"搜索请求失败，状态码: {response.status}",
                            url=url,
                            status_code=response.status
                        )

                    html_content = await response.text()
                    return self._parse_search_results(html_content, provider)

            except aiohttp.ClientError as e:
                raise NetworkError(f"网络请求错误: {str(e)}", url=url)

    def _parse_search_results(self, html_content: str, provider: str) -> List[SearchResult]:
        """解析搜索结果"""
        if provider == 'duckduckgo':
            return self._parse_duckduckgo_results(html_content)
        elif provider == 'google':
            return self._parse_google_results(html_content)
        elif provider == 'bing':
            return self._parse_bing_results(html_content)
        elif provider == 'searx':
            return self._parse_searx_results(html_content)
        else:
            raise ValueError(f"不支持的搜索引擎解析: {provider}")

    def _parse_duckduckgo_results(self, html_content: str) -> List[SearchResult]:
        """解析DuckDuckGo搜索结果"""
        import re

        results = []

        # DuckDuckGo的结果解析
        result_pattern = r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?<a[^>]*class="result__snippet"[^>]*>(.*?)</a>'

        matches = re.findall(result_pattern, html_content, re.DOTALL)
        for i, (url, title, snippet) in enumerate(matches[:20]):
            # 清理HTML标签
            title = re.sub(r'<[^>]+>', '', title).strip()
            snippet = re.sub(r'<[^>]+>', '', snippet).strip()

            if title and url:
                domain = self._extract_domain(url)
                results.append(SearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    position=i + 1,
                    domain=domain
                ))

        return results

    def _parse_google_results(self, html_content: str) -> List[SearchResult]:
        """解析Google搜索结果"""
        import re

        results = []

        # Google的结果解析（简化版）
        result_pattern = r'<div[^>]*class="g"[^>]*>.*?<h3[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?</h3>.*?<div[^>]*class="VwiC3b"[^>]*>(.*?)</div>'

        matches = re.findall(result_pattern, html_content, re.DOTALL)
        for i, (url, title, snippet) in enumerate(matches[:20]):
            # 清理HTML标签
            title = re.sub(r'<[^>]+>', '', title).strip()
            snippet = re.sub(r'<[^>]+>', '', snippet).strip()

            if title and url:
                domain = self._extract_domain(url)
                results.append(SearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    position=i + 1,
                    domain=domain
                ))

        return results

    def _parse_bing_results(self, html_content: str) -> List[SearchResult]:
        """解析Bing搜索结果"""
        import re

        results = []

        # Bing的结果解析（简化版）
        result_pattern = r'<li[^>]*class="b_algo"[^>]*>.*?<h2[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?</h2>.*?<div[^>]*class="b_caption"[^>]*>(.*?)</div>'

        matches = re.findall(result_pattern, html_content, re.DOTALL)
        for i, (url, title, snippet) in enumerate(matches[:20]):
            # 清理HTML标签
            title = re.sub(r'<[^>]+>', '', title).strip()
            snippet = re.sub(r'<[^>]+>', '', snippet).strip()

            if title and url:
                domain = self._extract_domain(url)
                results.append(SearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    position=i + 1,
                    domain=domain
                ))

        return results

    def _parse_searx_results(self, html_content: str) -> List[SearchResult]:
        """解析SearX搜索结果"""
        import re

        results = []

        # SearX的结果解析
        result_pattern = r'<article[^>]*class="result"[^>]*>.*?<h3[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?</h3>.*?<p[^>]*class="content"[^>]*>(.*?)</p>'

        matches = re.findall(result_pattern, html_content, re.DOTALL)
        for i, (url, title, snippet) in enumerate(matches[:20]):
            # 清理HTML标签
            title = re.sub(r'<[^>]+>', '', title).strip()
            snippet = re.sub(r'<[^>]+>', '', snippet).strip()

            if title and url:
                domain = self._extract_domain(url)
                results.append(SearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    position=i + 1,
                    domain=domain
                ))

        return results

    def _extract_domain(self, url: str) -> str:
        """从URL提取域名"""
        import urllib.parse
        try:
            parsed = urllib.parse.urlparse(url)
            return parsed.netloc
        except Exception:
            return "unknown"

    def _format_search_results(
        self,
        results: List[SearchResult],
        query: str,
        provider: str,
        from_cache: bool = False
    ) -> ToolResult:
        """格式化搜索结果"""
        formatted_results = []
        for result in results:
            formatted_results.append({
                'position': result.position,
                'title': result.title,
                'url': result.url,
                'snippet': result.snippet,
                'domain': result.domain
            })

        # 计算结果质量分数
        quality_score = self._calculate_quality_score(results)

        metadata = {
            'query': query,
            'provider': provider,
            'result_count': len(results),
            'from_cache': from_cache,
            'quality_score': quality_score,
            'search_timestamp': self._get_current_timestamp()
        }

        return ToolResult.success_result(
            data={
                'query': query,
                'provider': provider,
                'results': formatted_results,
                'total_results': len(results),
                'quality_score': quality_score,
                'search_info': {
                    'from_cache': from_cache,
                    'timestamp': metadata['search_timestamp']
                }
            },
            message=f"搜索完成，找到 {len(results)} 个结果",
            metadata=metadata
        )

    def _calculate_quality_score(self, results: List[SearchResult]) -> float:
        """计算搜索结果质量分数"""
        if not results:
            return 0.0

        score = 0.0
        for result in results:
            # 标题长度适中（20-100字符）
            title_len = len(result.title)
            if 20 <= title_len <= 100:
                score += 0.2
            elif 10 <= title_len <= 150:
                score += 0.1

            # 有描述片段
            if result.snippet and len(result.snippet) > 50:
                score += 0.3

            # URL看起来正常
            if result.url and not any(x in result.url.lower() for x in ['ad.', 'advertisement']):
                score += 0.2

            # 域名权威性（简化判断）
            trusted_domains = ['wikipedia.org', 'stackoverflow.com', 'github.com', 'medium.com']
            if any(trusted in result.domain for trusted in trusted_domains):
                score += 0.3

        return min(1.0, score / len(results))

    def _generate_cache_key(self, query: str, provider: str, language: str, region: str, time_range: Optional[str]) -> str:
        """生成缓存键"""
        key_parts = [query, provider, language, region]
        if time_range:
            key_parts.append(time_range)
        return '|'.join(key_parts)

    def _get_from_cache(self, cache_key: str) -> Optional[List[SearchResult]]:
        """从缓存获取结果"""
        import time

        if cache_key in self._search_cache:
            cached_results, cache_time = self._search_cache[cache_key]
            if time.time() - cache_time < self._cache_timeout:
                return cached_results
            else:
                del self._search_cache[cache_key]

        return None

    def _add_to_cache(self, cache_key: str, results: List[SearchResult]):
        """添加结果到缓存"""
        import time
        self._search_cache[cache_key] = (results, time.time())

        # 限制缓存大小
        if len(self._search_cache) > 100:
            oldest_key = min(self._search_cache.keys(), key=lambda k: self._search_cache[k][1])
            del self._search_cache[oldest_key]

    def _add_to_history(self, query: str, provider: str, result_count: int):
        """添加到搜索历史"""
        history_entry = {
            'query': query,
            'provider': provider,
            'result_count': result_count,
            'timestamp': self._get_current_timestamp()
        }

        self._search_history.append(history_entry)

        # 限制历史记录数量
        if len(self._search_history) > self._max_history:
            self._search_history = self._search_history[-self._max_history:]

    def _get_current_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()

    def get_search_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取搜索历史"""
        return self._search_history[-limit:] if limit > 0 else self._search_history

    def clear_history(self):
        """清空搜索历史"""
        self._search_history.clear()
        self.log_info("搜索历史已清空")

    def clear_cache(self):
        """清空搜索缓存"""
        self._search_cache.clear()
        self.log_info("搜索缓存已清空")

    def get_supported_providers(self) -> Dict[str, str]:
        """获取支持的搜索提供商"""
        return {provider: config['name'] for provider, config in self._provider_configs.items()}

    def _get_default_test_input(self) -> Dict[str, Any]:
        """获取默认测试输入"""
        return {
            "query": "Python LangChain",
            "provider": "duckduckgo",
            "max_results": 5
        }