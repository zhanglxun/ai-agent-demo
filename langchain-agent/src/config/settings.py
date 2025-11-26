"""
配置设置模块
使用Pydantic进行配置管理和验证

这个模块定义了Agent的所有配置项，包括：
- LLM提供商配置
- 记忆系统配置
- 工具系统配置
- 日志和调试配置
"""

import os
from typing import Optional, List, Dict, Any
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field, validator
# 尝试不同版本的pydantic-settings导入
try:
    from pydantic_settings import BaseSettings
except ImportError:
    try:
        from pydantic import BaseSettings
    except ImportError:
        # 如果都没有，使用普通的BaseModel
        BaseSettings = BaseModel

from ..utils.exceptions import ConfigurationError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class LLMConfig(BaseModel):
    """
    LLM配置类

    定义了各种LLM提供商的配置参数
    """

    # OpenAI配置
    openai_api_key: Optional[str] = Field(None, description="OpenAI API密钥")
    openai_model: str = Field("gpt-3.5-turbo", description="OpenAI模型名称")
    openai_temperature: float = Field(0.7, description="OpenAI生成温度", ge=0.0, le=2.0)
    openai_max_tokens: int = Field(1000, description="OpenAI最大token数", ge=1, le=8000)
    openai_timeout: int = Field(60, description="OpenAI请求超时时间(秒)", ge=1, le=300)

    # Anthropic配置
    anthropic_api_key: Optional[str] = Field(None, description="Anthropic API密钥")
    anthropic_model: str = Field("claude-3-haiku-20240307", description="Anthropic模型名称")
    anthropic_temperature: float = Field(0.7, description="Anthropic生成温度", ge=0.0, le=2.0)
    anthropic_max_tokens: int = Field(1000, description="Anthropic最大token数", ge=1, le=8000)
    anthropic_timeout: int = Field(60, description="Anthropic请求超时时间(秒)", ge=1, le=300)

    # 通用LLM配置
    default_provider: str = Field("openai", description="默认LLM提供商")
    fallback_provider: Optional[str] = Field(None, description="备用LLM提供商")

    @validator('default_provider')
    def validate_provider(cls, v):
        """验证LLM提供商"""
        allowed_providers = ['openai', 'anthropic']
        if v not in allowed_providers:
            raise ValueError(f"不支持的LLM提供商: {v}，支持的提供商: {allowed_providers}")
        return v

    @validator('fallback_provider')
    def validate_fallback_provider(cls, v, values):
        """验证备用提供商"""
        if v and v != values.get('default_provider'):
            allowed_providers = ['openai', 'anthropic']
            if v not in allowed_providers:
                raise ValueError(f"不支持的备用LLM提供商: {v}")
        return v


class MemoryConfig(BaseModel):
    """
    记忆系统配置类

    定义了记忆系统的各种配置参数
    """

    # 基础记忆配置
    memory_type: str = Field("buffer", description="记忆类型: buffer, vector, combined")
    max_token_limit: int = Field(2000, description="最大token限制", ge=100, le=10000)
    max_message_limit: int = Field(50, description="最大消息数量", ge=1, le=200)

    # 向量记忆配置
    enable_vector_memory: bool = Field(False, description="是否启用向量记忆")
    vector_embedding_model: str = Field("text-embedding-ada-002", description="向量嵌入模型")
    vector_store_path: Optional[str] = Field(None, description="向量存储路径")
    vector_similarity_threshold: float = Field(0.8, description="向量相似度阈值", ge=0.0, le=1.0)

    # 记忆持久化配置
    enable_persistence: bool = Field(False, description="是否启用记忆持久化")
    persistence_path: Optional[str] = Field(None, description="持久化存储路径")

    @validator('memory_type')
    def validate_memory_type(cls, v):
        """验证记忆类型"""
        allowed_types = ['buffer', 'vector', 'combined']
        if v not in allowed_types:
            raise ValueError(f"不支持的记忆类型: {v}，支持的类型: {allowed_types}")
        return v


class ToolsConfig(BaseModel):
    """
    工具系统配置类

    定义了工具系统的配置参数
    """

    # 工具启用配置
    enabled_tools: List[str] = Field(
        default_factory=lambda: ["calculator", "datetime", "text_processor", "web_search"],
        description="启用的工具列表"
    )

    # 网络搜索配置
    search_provider: str = Field("duckduckgo", description="搜索提供商: duckduckgo, serpapi")
    serpapi_key: Optional[str] = Field(None, description="SerpAPI密钥")
    search_timeout: int = Field(30, description="搜索超时时间(秒)", ge=5, le=120)
    max_search_results: int = Field(5, description="最大搜索结果数", ge=1, le=20)

    # 天气工具配置
    weather_api_key: Optional[str] = Field(None, description="天气API密钥")
    weather_provider: str = Field("mock", description="天气提供商: mock, openweathermap")

    # 工具执行配置
    tool_timeout: int = Field(60, description="工具执行超时时间(秒)", ge=5, le=300)
    max_tool_iterations: int = Field(10, description="最大工具迭代次数", ge=1, le=50)
    enable_tool_parallel: bool = Field(False, description="是否启用工具并行执行")

    @validator('search_provider')
    def validate_search_provider(cls, v):
        """验证搜索提供商"""
        allowed_providers = ['duckduckgo', 'serpapi']
        if v not in allowed_providers:
            raise ValueError(f"不支持的搜索提供商: {v}")
        return v


class AgentConfig(BaseSettings):
    """
    Agent主配置类

    这是配置系统的核心类，整合了所有子系统的配置
    """

    # 基础配置
    agent_name: str = Field("LangChain Agent", description="Agent名称")
    agent_description: str = Field("基于LangChain的智能助手", description="Agent描述")
    agent_type: str = Field("zero_shot", description="Agent类型: zero_shot, react, custom")

    # 子系统配置
    llm: LLMConfig = Field(default_factory=LLMConfig, description="LLM配置")
    memory: MemoryConfig = Field(default_factory=MemoryConfig, description="记忆系统配置")
    tools: ToolsConfig = Field(default_factory=ToolsConfig, description="工具系统配置")

    # 执行配置
    max_iterations: int = Field(15, description="最大执行迭代次数", ge=1, le=100)
    verbose: bool = Field(True, description="是否启用详细输出")
    handle_parsing_errors: bool = Field(True, description="是否处理解析错误")
    early_stopping_method: str = Field("generate", description="早期停止方法")

    # 日志配置
    log_level: str = Field("INFO", description="日志级别")
    log_file: Optional[str] = Field(None, description="日志文件路径")
    enable_rich_logging: bool = Field(True, description="是否启用Rich格式日志")

    # 调试配置
    debug_mode: bool = Field(False, description="是否启用调试模式")
    save_intermediate_steps: bool = Field(False, description="是否保存中间步骤")
    performance_monitoring: bool = Field(False, description="是否启用性能监控")

    class Config:
        """Pydantic配置"""
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = False
        extra = "allow"  # 允许额外的环境变量

        # 环境变量前缀映射
        env_prefixes = {
            "llm": "LLM_",
            "memory": "MEMORY_",
            "tools": "TOOLS_"
        }

    # 移除AgentType验证，LangChain 1.0中不再使用AgentType

    @validator('log_level')
    def validate_log_level(cls, v):
        """验证日志级别"""
        allowed_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in allowed_levels:
            raise ValueError(f"不支持的日志级别: {v}，支持的级别: {allowed_levels}")
        return v.upper()

    def __init__(self, **data):
        """初始化配置"""
        super().__init__(**data)

        # 验证关键配置
        self._validate_config()

        # 设置日志
        self._setup_logging()

        logger.info(f"配置加载成功: Agent={self.agent_name}, 类型={self.agent_type}")

    def _validate_config(self):
        """验证配置的完整性和一致性"""

        # 验证LLM配置
        if self.llm.default_provider == "openai" and not self.llm.openai_api_key:
            if not os.getenv("OPENAI_API_KEY"):
                raise ConfigurationError(
                    "OpenAI API密钥未配置",
                    config_key="llm.openai_api_key",
                    details={"provider": "openai"}
                )

        if self.llm.default_provider == "anthropic" and not self.llm.anthropic_api_key:
            if not os.getenv("ANTHROPIC_API_KEY"):
                raise ConfigurationError(
                    "Anthropic API密钥未配置",
                    config_key="llm.anthropic_api_key",
                    details={"provider": "anthropic"}
                )

        # 验证搜索配置
        if self.tools.search_provider == "serpapi" and not self.tools.serpapi_key:
            if not os.getenv("SERPAPI_KEY"):
                logger.warning("SerpAPI密钥未配置，将使用DuckDuckGo搜索")
                self.tools.search_provider = "duckduckgo"

        # 验证记忆配置
        if self.memory.enable_vector_memory and not self.memory.vector_store_path:
            # 设置默认向量存储路径
            project_root = Path(__file__).parent.parent.parent
            self.memory.vector_store_path = str(project_root / "data" / "vector_store")

        if self.memory.enable_persistence and not self.memory.persistence_path:
            # 设置默认持久化路径
            project_root = Path(__file__).parent.parent.parent
            self.memory.persistence_path = str(project_root / "data" / "memory")

    def _setup_logging(self):
        """设置日志系统"""
        from ..utils.logger import setup_logging

        setup_logging(
            level=self.log_level,
            log_file=self.log_file,
            rich_format=self.enable_rich_logging
        )

    def get_llm_config(self, provider: str = None) -> LLMConfig:
        """获取LLM配置"""
        if provider is None:
            provider = self.llm.default_provider
        return self.llm

    def get_enabled_tools(self) -> List[str]:
        """获取启用的工具列表"""
        return self.tools.enabled_tools

    def is_tool_enabled(self, tool_name: str) -> bool:
        """检查工具是否启用"""
        return tool_name in self.tools.enabled_tools

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return self.dict()

    @classmethod
    def from_env(cls, env_file: str = None) -> "AgentConfig":
        """从环境变量创建配置"""
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()

        return cls()

    def save_to_file(self, file_path: str):
        """保存配置到文件"""
        import json

        config_dict = self.to_dict()

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

        logger.info(f"配置已保存到: {file_path}")

    @classmethod
    def load_from_file(cls, file_path: str) -> "AgentConfig":
        """从文件加载配置"""
        import json

        if not os.path.exists(file_path):
            raise ConfigurationError(f"配置文件不存在: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as f:
            config_dict = json.load(f)

        logger.info(f"配置已从文件加载: {file_path}")
        return cls(**config_dict)


def get_config(env_file: str = None) -> AgentConfig:
    """
    获取全局配置实例

    Args:
        env_file: 环境变量文件路径

    Returns:
        AgentConfig实例
    """
    return AgentConfig.from_env(env_file)


def load_config_from_env(env_file: str = None) -> AgentConfig:
    """
    从环境变量加载配置

    Args:
        env_file: 环境变量文件路径

    Returns:
        AgentConfig实例
    """
    return AgentConfig.from_env(env_file)