"""
基础数据模型定义
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class Role(Enum):
    """消息角色枚举"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(BaseModel):
    """消息模型"""
    role: Role
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None


class ToolResult(BaseModel):
    """工具执行结果"""
    tool_name: str
    success: bool
    result: Any
    error: Optional[str] = None
    execution_time: Optional[float] = None


class Memory(BaseModel):
    """记忆模型"""
    id: str
    content: str
    memory_type: str  # short_term, long_term, episodic
    importance: float = Field(default=1.0, ge=0.0, le=1.0)
    timestamp: datetime = Field(default_factory=datetime.now)
    tags: List[str] = Field(default_factory=list)


class AgentState(BaseModel):
    """Agent状态模型"""
    messages: List[Message] = Field(default_factory=list)
    memory: List[Memory] = Field(default_factory=list)
    current_step: int = Field(default=0)
    max_steps: int = Field(default=10)
    is_completed: bool = Field(default=False)
    context: Dict[str, Any] = Field(default_factory=dict)


class BaseLLM(ABC):
    """LLM接口基类"""

    @abstractmethod
    async def chat(self, messages: List[Message], **kwargs) -> str:
        """聊天接口"""
        pass

    @abstractmethod
    async def get_embedding(self, text: str) -> List[float]:
        """获取文本嵌入"""
        pass


class BaseTool(ABC):
    """工具接口基类"""

    name: str = ""
    description: str = ""
    parameters: Dict[str, Any] = {}

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """执行工具"""
        pass

    def to_openai_schema(self) -> Dict[str, Any]:
        """转换为OpenAI工具schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }