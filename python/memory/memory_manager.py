"""
记忆管理模块
实现短期记忆、长期记忆和情景记忆的管理
"""
import asyncio
import hashlib
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

from models.base import Memory, Message, Role
from config import settings


class MemoryManager:
    """记忆管理器"""

    def __init__(self):
        self.short_term_memory: List[Memory] = []
        self.long_term_memory: List[Memory] = []
        self.episodic_memory: List[Memory] = []
        self.max_short_term = 20  # 短期记忆最大容量
        self.max_long_term = settings.MEMORY_SIZE  # 长期记忆最大容量

    async def add_memory(self, content: str, memory_type: str = "short_term",
                       importance: float = 1.0, tags: List[str] = None) -> str:
        """添加记忆"""
        memory_id = hashlib.md5(f"{content}{datetime.now()}".encode()).hexdigest()

        memory = Memory(
            id=memory_id,
            content=content,
            memory_type=memory_type,
            importance=importance,
            tags=tags or []
        )

        if memory_type == "short_term":
            self.short_term_memory.append(memory)
            # 如果超过容量，移除最旧的记忆
            if len(self.short_term_memory) > self.max_short_term:
                old_memory = self.short_term_memory.pop(0)
                # 将重要的旧记忆转移到长期记忆
                if old_memory.importance > 0.7:
                    await self._promote_to_long_term(old_memory)

        elif memory_type == "long_term":
            self.long_term_memory.append(memory)
            if len(self.long_term_memory) > self.max_long_term:
                # 移除重要性最低的记忆
                self.long_term_memory.sort(key=lambda x: (x.importance, x.timestamp))
                self.long_term_memory.pop(0)

        elif memory_type == "episodic":
            self.episodic_memory.append(memory)

        return memory_id

    async def _promote_to_long_term(self, memory: Memory):
        """将记忆提升为长期记忆"""
        memory.memory_type = "long_term"
        memory.importance *= 0.9  # 略微降低重要性
        await self.add_memory(
            memory.content,
            "long_term",
            memory.importance,
            memory.tags
        )

    async def search_memory(self, query: str, memory_type: str = None,
                          limit: int = 5) -> List[Memory]:
        """搜索记忆"""
        all_memories = []

        if memory_type is None or memory_type == "short_term":
            all_memories.extend(self.short_term_memory)
        if memory_type is None or memory_type == "long_term":
            all_memories.extend(self.long_term_memory)
        if memory_type is None or memory_type == "episodic":
            all_memories.extend(self.episodic_memory)

        # 简单的关键词匹配搜索
        query_lower = query.lower()
        scored_memories = []

        for memory in all_memories:
            score = 0
            content_lower = memory.content.lower()

            # 完全匹配得分最高
            if query_lower in content_lower:
                score += 10

            # 标签匹配
            for tag in memory.tags:
                if query_lower in tag.lower():
                    score += 5

            # 重要性加成
            score += memory.importance * 3

            # 时间新鲜度加成
            days_old = (datetime.now() - memory.timestamp).days
            freshness_score = max(0, 10 - days_old * 0.1)
            score += freshness_score

            if score > 0:
                scored_memories.append((memory, score))

        # 按得分排序并返回前N个
        scored_memories.sort(key=lambda x: x[1], reverse=True)
        return [memory for memory, score in scored_memories[:limit]]

    async def get_context_window(self, max_tokens: int = 4000) -> str:
        """获取上下文窗口内容"""
        context_parts = []

        # 添加最近的短期记忆
        recent_memories = sorted(
            self.short_term_memory,
            key=lambda x: x.timestamp,
            reverse=True
        )[:5]

        for memory in recent_memories:
            context_parts.append(f"[{memory.memory_type}] {memory.content}")

        # 添加相关长期记忆
        if self.short_term_memory:
            last_content = self.short_term_memory[-1].content
            relevant_memories = await self.search_memory(last_content, "long_term", 3)
            for memory in relevant_memories:
                context_parts.append(f"[long_term] {memory.content}")

        return "\n".join(context_parts)

    async def compress_memory(self) -> Dict[str, Any]:
        """压缩和总结记忆"""
        summary = {
            "total_short_term": len(self.short_term_memory),
            "total_long_term": len(self.long_term_memory),
            "total_episodic": len(self.episodic_memory),
            "recent_themes": [],
            "important_facts": []
        }

        # 提取最近的主题
        recent_memories = sorted(
            self.short_term_memory[-10:],
            key=lambda x: x.timestamp
        )

        # 简单的主题提取（基于标签）
        tag_counts = {}
        for memory in recent_memories:
            for tag in memory.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        summary["recent_themes"] = sorted(
            tag_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]

        # 提取重要事实
        important_memories = sorted(
            self.long_term_memory,
            key=lambda x: x.importance,
            reverse=True
        )[:3]

        summary["important_facts"] = [
            memory.content for memory in important_memories
        ]

        return summary

    async def clear_old_memories(self, days: int = 30):
        """清理旧记忆"""
        cutoff_date = datetime.now() - timedelta(days=days)

        # 清理旧的短期记忆
        self.short_term_memory = [
            memory for memory in self.short_term_memory
            if memory.timestamp > cutoff_date
        ]

        # 清理旧的情景记忆
        self.episodic_memory = [
            memory for memory in self.episodic_memory
            if memory.timestamp > cutoff_date
        ]

    async def export_memories(self, filepath: str):
        """导出记忆到文件"""
        export_data = {
            "short_term": [memory.dict() for memory in self.short_term_memory],
            "long_term": [memory.dict() for memory in self.long_term_memory],
            "episodic": [memory.dict() for memory in self.episodic_memory],
            "export_time": datetime.now().isoformat()
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2, default=str)

    async def import_memories(self, filepath: str):
        """从文件导入记忆"""
        with open(filepath, 'r', encoding='utf-8') as f:
            import_data = json.load(f)

        for memory_data in import_data.get("short_term", []):
            memory = Memory(**memory_data)
            self.short_term_memory.append(memory)

        for memory_data in import_data.get("long_term", []):
            memory = Memory(**memory_data)
            self.long_term_memory.append(memory)

        for memory_data in import_data.get("episodic", []):
            memory = Memory(**memory_data)
            self.episodic_memory.append(memory)