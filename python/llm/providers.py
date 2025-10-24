"""
LLM提供商实现
支持OpenAI、Anthropic等多种LLM服务
"""
import asyncio
from typing import List, Dict, Any, Optional
import openai
from anthropic import AsyncAnthropic
import httpx

from models.base import BaseLLM, Message, Role
from config import settings


class OpenAILLM(BaseLLM):
    """OpenAI LLM提供商"""

    def __init__(self, model: str = None):
        self.model = model or settings.DEFAULT_MODEL
        self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def chat(self, messages: List[Message], **kwargs) -> str:
        """OpenAI聊天接口"""
        openai_messages = [
            {"role": msg.role.value, "content": msg.content}
            for msg in messages
        ]

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=openai_messages,
                temperature=kwargs.get("temperature", settings.TEMPERATURE),
                max_tokens=kwargs.get("max_tokens", 2000),
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API调用失败: {str(e)}")

    async def get_embedding(self, text: str) -> List[float]:
        """获取文本嵌入"""
        try:
            response = await self.client.embeddings.create(
                model="text-embedding-ada-002",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            raise Exception(f"OpenAI嵌入获取失败: {str(e)}")


class AnthropicLLM(BaseLLM):
    """Anthropic Claude LLM提供商"""

    def __init__(self, model: str = "claude-3-sonnet-20240229"):
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = model

    async def chat(self, messages: List[Message], **kwargs) -> str:
        """Claude聊天接口"""
        # 转换消息格式
        system_message = ""
        user_messages = []

        for msg in messages:
            if msg.role == Role.SYSTEM:
                system_message = msg.content
            else:
                user_messages.append({
                    "role": msg.role.value,
                    "content": msg.content
                })

        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=kwargs.get("max_tokens", 2000),
                temperature=kwargs.get("temperature", settings.TEMPERATURE),
                system=system_message,
                messages=user_messages
            )
            return response.content[0].text
        except Exception as e:
            raise Exception(f"Anthropic API调用失败: {str(e)}")

    async def get_embedding(self, text: str) -> List[float]:
        """Anthropic暂不提供嵌入API，使用OpenAI替代"""
        openai_llm = OpenAILLM()
        return await openai_llm.get_embedding(text)


class GoogleLLM(BaseLLM):
    """Google Gemini LLM提供商"""

    def __init__(self, model: str = "gemini-pro"):
        self.model = model
        self.api_key = settings.GOOGLE_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    async def chat(self, messages: List[Message], **kwargs) -> str:
        """Google Gemini聊天接口"""
        headers = {"Content-Type": "application/json"}
        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"

        # 转换消息格式
        contents = []
        for msg in messages:
            if msg.role != Role.SYSTEM:  # Gemini暂时不支持系统消息
                contents.append({
                    "role": "user" if msg.role in [Role.USER, Role.SYSTEM] else "model",
                    "parts": [{"text": msg.content}]
                })

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": kwargs.get("temperature", settings.TEMPERATURE),
                "maxOutputTokens": kwargs.get("max_tokens", 2000),
            }
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]

    async def get_embedding(self, text: str) -> List[float]:
        """Google嵌入API"""
        # 实现Google嵌入API调用
        openai_llm = OpenAILLM()
        return await openai_llm.get_embedding(text)


class LLMFactory:
    """LLM工厂类"""

    @staticmethod
    def create_llm(provider: str = None, model: str = None) -> BaseLLM:
        """创建LLM实例"""
        provider = provider or settings.DEFAULT_LLM
        model = model or settings.DEFAULT_MODEL

        if provider == "openai":
            return OpenAILLM(model=model)
        elif provider == "anthropic":
            return AnthropicLLM(model=model)
        elif provider == "google":
            if not settings.GOOGLE_API_KEY:
                raise ValueError("Google API Key未配置")
            return GoogleLLM(model=model)
        else:
            raise ValueError(f"不支持的LLM提供商: {provider}")