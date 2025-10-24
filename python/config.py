"""
配置管理模块
使用Pydantic进行配置验证和管理
"""
from typing import Optional, List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    # LLM配置
    OPENAI_API_KEY: str = Field(..., description="OpenAI API密钥")
    ANTHROPIC_API_KEY: str = Field(..., description="Anthropic API密钥")
    GOOGLE_API_KEY: Optional[str] = Field(None, description="Google API密钥")

    # 默认LLM配置
    DEFAULT_LLM: str = "openai"  # openai, anthropic, google
    DEFAULT_MODEL: str = "gpt-4.1-2025-04-14"

    # 数据库配置
    DATABASE_URL: str = Field(
        default="postgresql://user:password@localhost:5432/ai_agent",
        description="数据库连接URL"
    )
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis连接URL"
    )

    # 第三方API配置
    SERPER_API_KEY: Optional[str] = Field(None, description="搜索引擎API密钥")
    WEATHER_API_KEY: Optional[str] = Field(None, description="天气API密钥")

    # Agent配置
    LOG_LEVEL: str = Field(default="INFO", description="日志级别")
    MAX_STEPS: int = Field(default=10, description="最大执行步骤数")
    MEMORY_SIZE: int = Field(default=100, description="记忆大小")
    TEMPERATURE: float = Field(default=0.7, description="LLM温度参数")

    # 性能配置
    MAX_CONCURRENT_TOOLS: int = Field(default=5, description="最大并发工具调用数")
    TIMEOUT: int = Field(default=30, description="请求超时时间(秒)")


# 全局配置实例
settings = Settings()