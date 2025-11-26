"""
文本处理工具模块
提供全面的文本分析和处理功能

功能特性：
1. 文本统计（字数、词数、句子数等）
2. 文本转换（大小写、编码、格式等）
3. 文本分析（情感分析、关键词提取等）
4. 文本生成（摘要、续写等）
5. 多语言支持
6. 正则表达式处理
"""

import re
import json
from typing import Any, Dict, List, Optional, Union, Type
from dataclasses import dataclass
from pydantic import BaseModel, Field, validator

from .base import BaseCustomTool, ToolResult
from ..utils.exceptions import ToolExecutionError


class TextInput(BaseModel):
    """文本处理工具的输入参数模式"""

    operation: str = Field(..., description="操作类型")
    text: str = Field(..., description="要处理的文本")
    target_language: Optional[str] = Field(None, description="目标语言（用于翻译等）")
    pattern: Optional[str] = Field(None, description="正则表达式模式")
    replacement: Optional[str] = Field(None, description="替换文本")
    encoding: str = Field("utf-8", description="文本编码")
    max_length: Optional[int] = Field(None, description="最大长度限制")

    @validator('operation')
    def validate_operation(cls, v):
        """验证操作类型"""
        allowed_operations = [
            # 统计类
            'word_count', 'char_count', 'sentence_count', 'line_count',
            'paragraph_count', 'readability_score',

            # 转换类
            'to_uppercase', 'to_lowercase', 'to_title_case', 'capitalize',
            'reverse_text', 'remove_spaces', 'normalize_whitespace',

            # 分析类
            'extract_keywords', 'sentiment_analysis', 'language_detection',
            'extract_urls', 'extract_emails', 'extract_phone_numbers',

            # 搜索替换类
            'find_pattern', 'replace_pattern', 'extract_pattern',

            # 生成类
            'generate_summary', 'extract_tldr',

            # 格式化类
            'format_json', 'format_xml', 'format_csv',

            # 编码类
            'encode_base64', 'decode_base64', 'url_encode', 'url_decode'
        ]
        if v not in allowed_operations:
            raise ValueError(f"不支持的操作类型: {v}")
        return v


@dataclass
class TextStats:
    """文本统计数据"""
    char_count: int = 0
    word_count: int = 0
    sentence_count: int = 0
    line_count: int = 0
    paragraph_count: int = 0
    space_count: int = 0
    punctuation_count: int = 0
    avg_word_length: float = 0.0
    readability_score: float = 0.0


class TextProcessorTool(BaseCustomTool):
    """
    文本处理工具

    提供全面的文本处理功能，包括：
    - 文本统计和分析
    - 文本格式转换
    - 正则表达式处理
    - 数据提取和清理
    - 编码转换
    """

    name: str = "text_processor"
    description: str = "文本处理工具，支持统计、转换、分析和格式化"
    category: str = "text_processing"
    version: str = "2.0.0"
    author: str = "LangChain Agent Team"

    # Pydantic参数模式
    args_schema: Type[BaseModel] = TextInput

    def __init__(self, **kwargs):
        """初始化文本处理工具"""
        # 常用正则表达式模式
        self._regex_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            'url': r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?)?',
            'ipv4': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
            'date': r'\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b|\b\d{1,2}[-/]\d{1,2}[-/]\d{4}\b',
            'time': r'\b\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?\b',
            'price': r'\$\d+(?:,\d{3})*(?:\.\d{2})?|\d+(?:,\d{3})*(?:\.\d{2})?\s*(?:USD|CNY|EUR|GBP)',
            'hashtag': r'#[\w\u4e00-\u9fff]+',
            'mention': r'@[\w\u4e00-\u9fff]+',
        }

        # 情感词典（简化版）
        self._sentiment_words = {
            'positive': [
                '好', '棒', '优秀', '完美', '满意', '喜欢', '爱', '高兴', '开心', '快乐',
                'good', 'great', 'excellent', 'perfect', 'amazing', 'wonderful', 'fantastic',
                'love', 'like', 'happy', 'joy', 'pleased', 'satisfied'
            ],
            'negative': [
                '差', '糟', '坏', '失望', '难过', '伤心', '生气', '愤怒', '讨厌', '恨',
                'bad', 'terrible', 'awful', 'horrible', 'disappointed', 'sad', 'angry',
                'hate', 'dislike', 'unhappy', 'worst', 'poor'
            ]
        }

        # 常见停用词
        self._stop_words = {
            'chinese': [
                '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个',
                '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好',
                '自己', '这', '那', '里', '就是', '还', '把', '比', '或者', '因为', '所以'
            ],
            'english': [
                'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i',
                'it', 'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at',
                'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she'
            ]
        }

        super().__init__(**kwargs)

    def _execute(self, **kwargs) -> ToolResult:
        """
        执行文本处理操作

        Args:
            **kwargs: 包含操作参数

        Returns:
            ToolResult: 处理结果
        """
        operation = kwargs.get('operation')
        text = kwargs.get('text', '')

        try:
            self.log_debug(f"开始执行文本操作: {operation}, 文本长度: {len(text)}")

            # 根据操作类型执行不同的功能
            if operation == 'word_count':
                result = self._count_words(text)
            elif operation == 'char_count':
                result = self._count_chars(text)
            elif operation == 'sentence_count':
                result = self._count_sentences(text)
            elif operation == 'line_count':
                result = self._count_lines(text)
            elif operation == 'paragraph_count':
                result = self._count_paragraphs(text)
            elif operation == 'readability_score':
                result = self._calculate_readability(text)
            elif operation in ['to_uppercase', 'to_lowercase', 'to_title_case', 'capitalize']:
                result = self._convert_case(text, operation)
            elif operation == 'reverse_text':
                result = self._reverse_text(text)
            elif operation in ['remove_spaces', 'normalize_whitespace']:
                result = self._process_whitespace(text, operation)
            elif operation == 'extract_keywords':
                result = self._extract_keywords(text, kwargs.get('target_language', 'auto'))
            elif operation == 'sentiment_analysis':
                result = self._analyze_sentiment(text)
            elif operation == 'language_detection':
                result = self._detect_language(text)
            elif operation in ['extract_urls', 'extract_emails', 'extract_phone_numbers']:
                result = self._extract_patterns(text, operation.replace('extract_', ''))
            elif operation == 'find_pattern':
                result = self._find_pattern(text, kwargs.get('pattern', ''))
            elif operation == 'replace_pattern':
                result = self._replace_pattern(
                    text,
                    kwargs.get('pattern', ''),
                    kwargs.get('replacement', '')
                )
            elif operation == 'extract_pattern':
                result = self._extract_pattern(text, kwargs.get('pattern', ''))
            elif operation == 'generate_summary':
                result = self._generate_summary(text)
            elif operation == 'extract_tldr':
                result = self._extract_tldr(text)
            elif operation == 'format_json':
                result = self._format_json(text)
            elif operation in ['encode_base64', 'decode_base64', 'url_encode', 'url_decode']:
                result = self._encode_decode(text, operation)
            else:
                raise ValueError(f"不支持的操作: {operation}")

            return ToolResult.success_result(
                data=result,
                message=f"文本处理完成: {operation}",
                metadata={
                    "operation": operation,
                    "original_length": len(text),
                    "result_type": type(result).__name__
                }
            )

        except Exception as e:
            error_msg = f"文本处理失败: {str(e)}"
            self.log_error(error_msg)
            return ToolResult.error_result(
                message=error_msg,
                error=e,
                metadata={"operation": operation}
            )

    def _count_words(self, text: str) -> Dict[str, Any]:
        """统计词数"""
        # 支持中英文分词
        chinese_words = re.findall(r'[\u4e00-\u9fff]+', text)
        english_words = re.findall(r'\b[a-zA-Z]+\b', text)

        total_words = len(chinese_words) + len(english_words)

        return {
            'total_words': total_words,
            'chinese_words': len(chinese_words),
            'english_words': len(english_words),
            'words_list': chinese_words + english_words
        }

    def _count_chars(self, text: str) -> Dict[str, Any]:
        """统计字符数"""
        chars_no_spaces = len(text.replace(' ', '').replace('\t', '').replace('\n', ''))
        spaces = len(text) - len(text.replace(' ', ''))

        return {
            'total_chars': len(text),
            'chars_no_spaces': chars_no_spaces,
            'spaces': spaces,
            'unique_chars': len(set(text))
        }

    def _count_sentences(self, text: str) -> Dict[str, Any]:
        """统计句子数"""
        sentences = re.split(r'[.!?。！？]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        return {
            'sentence_count': len(sentences),
            'sentences': sentences
        }

    def _count_lines(self, text: str) -> Dict[str, Any]:
        """统计行数"""
        lines = text.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]

        return {
            'total_lines': len(lines),
            'non_empty_lines': len(non_empty_lines),
            'empty_lines': len(lines) - len(non_empty_lines)
        }

    def _count_paragraphs(self, text: str) -> Dict[str, Any]:
        """统计段落数"""
        paragraphs = re.split(r'\n\s*\n', text)
        non_empty_paragraphs = [p.strip() for p in paragraphs if p.strip()]

        return {
            'total_paragraphs': len(paragraphs),
            'non_empty_paragraphs': len(non_empty_paragraphs),
            'paragraphs': non_empty_paragraphs
        }

    def _calculate_readability(self, text: str) -> Dict[str, Any]:
        """计算可读性分数"""
        words = self._count_words(text)
        sentences = self._count_sentences(text)
        chars = self._count_chars(text)

        total_words = words['total_words']
        total_sentences = sentences['sentence_count']
        total_chars = chars['total_chars']

        if total_sentences == 0 or total_words == 0:
            score = 0
        else:
            # 简化的可读性分数计算
            avg_sentence_length = total_words / total_sentences
            avg_word_length = total_chars / total_words

            # 基于平均句长和词长的可读性评分（0-100，越高越容易阅读）
            score = max(0, min(100, 100 - (avg_sentence_length * 2 + avg_word_length * 5)))

        return {
            'readability_score': round(score, 2),
            'avg_sentence_length': total_words / total_sentences if total_sentences > 0 else 0,
            'avg_word_length': total_chars / total_words if total_words > 0 else 0,
            'difficulty': self._get_difficulty_level(score)
        }

    def _get_difficulty_level(self, score: float) -> str:
        """根据分数获取难度级别"""
        if score >= 80:
            return "非常容易"
        elif score >= 60:
            return "容易"
        elif score >= 40:
            return "中等"
        elif score >= 20:
            return "困难"
        else:
            return "非常困难"

    def _convert_case(self, text: str, operation: str) -> Dict[str, Any]:
        """转换大小写"""
        if operation == 'to_uppercase':
            result = text.upper()
        elif operation == 'to_lowercase':
            result = text.lower()
        elif operation == 'to_title_case':
            result = text.title()
        elif operation == 'capitalize':
            result = text.capitalize()
        else:
            result = text

        return {
            'original_text': text,
            'converted_text': result,
            'operation': operation
        }

    def _reverse_text(self, text: str) -> Dict[str, Any]:
        """反转文本"""
        return {
            'original_text': text,
            'reversed_text': text[::-1],
            'word_reversed': ' '.join([word[::-1] for word in text.split()])
        }

    def _process_whitespace(self, text: str, operation: str) -> Dict[str, Any]:
        """处理空白字符"""
        if operation == 'remove_spaces':
            result = text.replace(' ', '').replace('\t', '').replace('\n', '')
        elif operation == 'normalize_whitespace':
            # 标准化空白字符：多个空格转为一个，去除首尾空格
            result = re.sub(r'\s+', ' ', text).strip()
        else:
            result = text

        return {
            'original_text': text,
            'processed_text': result,
            'operation': operation
        }

    def _extract_keywords(self, text: str, language: str = 'auto') -> Dict[str, Any]:
        """提取关键词"""
        # 简化的关键词提取（实际应用中可以使用TF-IDF等算法）

        # 检测语言
        if language == 'auto':
            detected_lang = self._detect_language(text)
            language = detected_lang.get('language', 'unknown')

        # 分词
        if language == 'chinese':
            words = re.findall(r'[\u4e00-\u9fff]+', text)
            stop_words = self._stop_words['chinese']
        else:
            words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
            stop_words = self._stop_words['english']

        # 过滤停用词和短词
        keywords = []
        for word in words:
            if len(word) > 1 and word not in stop_words:
                keywords.append(word)

        # 统计词频
        word_freq = {}
        for word in keywords:
            word_freq[word] = word_freq.get(word, 0) + 1

        # 按频率排序
        sorted_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)

        return {
            'keywords': dict(sorted_keywords[:20]),  # 返回前20个关键词
            'total_keywords': len(keywords),
            'language': language,
            'top_keywords': [word for word, freq in sorted_keywords[:10]]
        }

    def _analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """情感分析"""
        text_lower = text.lower()

        positive_score = 0
        negative_score = 0

        # 统计积极词汇
        for word in self._sentiment_words['positive']:
            if word in text_lower:
                positive_score += text_lower.count(word)

        # 统计消极词汇
        for word in self._sentiment_words['negative']:
            if word in text_lower:
                negative_score += text_lower.count(word)

        # 计算情感分数
        total_score = positive_score + negative_score
        if total_score == 0:
            sentiment_score = 0
            sentiment = 'neutral'
        else:
            sentiment_score = (positive_score - negative_score) / total_score
            if sentiment_score > 0.1:
                sentiment = 'positive'
            elif sentiment_score < -0.1:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'

        return {
            'sentiment': sentiment,
            'sentiment_score': round(sentiment_score, 3),
            'positive_score': positive_score,
            'negative_score': negative_score,
            'confidence': abs(sentiment_score)
        }

    def _detect_language(self, text: str) -> Dict[str, Any]:
        """检测语言"""
        # 简化的语言检测
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))

        total_chars = chinese_chars + english_chars

        if total_chars == 0:
            language = 'unknown'
            confidence = 0
        else:
            chinese_ratio = chinese_chars / total_chars
            english_ratio = english_chars / total_chars

            if chinese_ratio > 0.3:
                language = 'chinese'
                confidence = chinese_ratio
            elif english_ratio > 0.7:
                language = 'english'
                confidence = english_ratio
            else:
                language = 'mixed'
                confidence = max(chinese_ratio, english_ratio)

        return {
            'language': language,
            'confidence': round(confidence, 3),
            'chinese_ratio': chinese_chars / total_chars if total_chars > 0 else 0,
            'english_ratio': english_chars / total_chars if total_chars > 0 else 0
        }

    def _extract_patterns(self, text: str, pattern_name: str) -> Dict[str, Any]:
        """提取常见模式"""
        if pattern_name not in self._regex_patterns:
            raise ValueError(f"不支持的模式类型: {pattern_name}")

        pattern = self._regex_patterns[pattern_name]
        matches = re.findall(pattern, text, re.IGNORECASE)

        return {
            'pattern': pattern_name,
            'matches': list(set(matches)),  # 去重
            'count': len(matches),
            'total_matches': len(matches)  # 包含重复的总数
        }

    def _find_pattern(self, text: str, pattern: str) -> Dict[str, Any]:
        """查找自定义模式"""
        try:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            results = []

            for match in matches:
                results.append({
                    'match': match.group(),
                    'start': match.start(),
                    'end': match.end(),
                    'line': text[:match.start()].count('\n') + 1
                })

            return {
                'pattern': pattern,
                'matches': results,
                'count': len(results)
            }
        except re.error as e:
            raise ValueError(f"无效的正则表达式: {e}")

    def _replace_pattern(self, text: str, pattern: str, replacement: str) -> Dict[str, Any]:
        """替换模式"""
        try:
            result = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

            return {
                'original_text': text,
                'replaced_text': result,
                'pattern': pattern,
                'replacement': replacement,
                'changes_made': text != result
            }
        except re.error as e:
            raise ValueError(f"无效的正则表达式: {e}")

    def _extract_pattern(self, text: str, pattern: str) -> Dict[str, Any]:
        """提取匹配模式的内容"""
        try:
            matches = re.findall(pattern, text, re.IGNORECASE)

            return {
                'pattern': pattern,
                'matches': matches,
                'count': len(matches)
            }
        except re.error as e:
            raise ValueError(f"无效的正则表达式: {e}")

    def _generate_summary(self, text: str) -> Dict[str, Any]:
        """生成摘要（简化版）"""
        sentences = re.split(r'[.!?。！？]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) <= 3:
            summary = text
        else:
            # 简单的摘要策略：取前3句和最后1句
            summary = '。'.join(sentences[:3]) + '。' + sentences[-1] + '。'

        return {
            'original_text': text,
            'summary': summary,
            'compression_ratio': len(summary) / len(text) if text else 0,
            'sentence_reduction': len(sentences) - len(re.split(r'[.!?。！？]+', summary))
        }

    def _extract_tldr(self, text: str) -> Dict[str, Any]:
        """提取TL;DR（太长不看）"""
        # 简化策略：提取第一句话
        sentences = re.split(r'[.!?。！？]+', text)
        first_sentence = sentences[0].strip() if sentences else ""

        return {
            'tldr': first_sentence,
            'original_length': len(text),
            'tldr_length': len(first_sentence),
            'compression_ratio': len(first_sentence) / len(text) if text else 0
        }

    def _format_json(self, text: str) -> Dict[str, Any]:
        """格式化JSON"""
        try:
            # 尝试解析JSON
            if text.strip().startswith('{') or text.strip().startswith('['):
                parsed = json.loads(text)
                formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
                is_valid = True
            else:
                # 如果不是JSON格式，尝试将文本包装成JSON
                wrapped = {"content": text}
                formatted = json.dumps(wrapped, indent=2, ensure_ascii=False)
                is_valid = False

            return {
                'original_text': text,
                'formatted_json': formatted,
                'is_valid_json': is_valid
            }
        except json.JSONDecodeError as e:
            return {
                'original_text': text,
                'error': f"无效的JSON格式: {e}",
                'is_valid_json': False
            }

    def _encode_decode(self, text: str, operation: str) -> Dict[str, Any]:
        """编码解码操作"""
        try:
            if operation == 'encode_base64':
                import base64
                result = base64.b64encode(text.encode('utf-8')).decode('utf-8')
            elif operation == 'decode_base64':
                import base64
                result = base64.b64decode(text.encode('utf-8')).decode('utf-8')
            elif operation == 'url_encode':
                import urllib.parse
                result = urllib.parse.quote(text.encode('utf-8'))
            elif operation == 'url_decode':
                import urllib.parse
                result = urllib.parse.unquote(text)
            else:
                result = text

            return {
                'original_text': text,
                'result': result,
                'operation': operation
            }
        except Exception as e:
            return {
                'original_text': text,
                'error': f"{operation}失败: {e}",
                'operation': operation
            }

    def get_supported_operations(self) -> Dict[str, str]:
        """获取支持的操作列表"""
        return {
            '统计类': {
                'word_count': '词数统计',
                'char_count': '字符统计',
                'sentence_count': '句子统计',
                'line_count': '行数统计',
                'paragraph_count': '段落数统计',
                'readability_score': '可读性评分'
            },
            '转换类': {
                'to_uppercase': '转大写',
                'to_lowercase': '转小写',
                'to_title_case': '标题格式',
                'capitalize': '首字母大写',
                'reverse_text': '反转文本',
                'remove_spaces': '移除空格',
                'normalize_whitespace': '标准化空白'
            },
            '分析类': {
                'extract_keywords': '提取关键词',
                'sentiment_analysis': '情感分析',
                'language_detection': '语言检测',
                'extract_urls': '提取URL',
                'extract_emails': '提取邮箱',
                'extract_phone_numbers': '提取电话号码'
            }
        }

    def _get_default_test_input(self) -> Dict[str, Any]:
        """获取默认测试输入"""
        return {
            "operation": "word_count",
            "text": "Hello, 世界! This is a test text for text processing tool."
        }