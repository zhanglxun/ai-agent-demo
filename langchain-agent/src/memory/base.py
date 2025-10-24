"""
记忆基类模块
定义所有记忆系统的基础接口和通用功能

这个模块提供了：
1. BaseMemory: 所有记忆系统的基类
2. 记忆数据结构定义
3. 记忆管理接口
4. 性能监控
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime

from ..utils.logger import LoggerMixin
from ..utils.exceptions import MemoryError


@dataclass
class MemoryEntry:
    """记忆条目"""
    content: str
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)
    entry_id: str = field(default="")
    importance: float = field(default=1.0)  # 重要性评分，0-1

    def __post_init__(self):
        """初始化后处理"""
        if not self.entry_id:
            import uuid
            self.entry_id = str(uuid.uuid4())


@dataclass
class MemoryStats:
    """记忆统计信息"""
    total_entries: int = 0
    total_size: int = 0  # 字节大小
    oldest_entry: Optional[datetime] = None
    newest_entry: Optional[datetime] = None
    average_importance: float = 0.0
    access_count: int = 0
    last_access: Optional[datetime] = None


class BaseMemory(LoggerMixin, ABC):
    """
    记忆系统基类

    所有记忆系统都应该继承这个基类，它提供了：
    1. 标准化的记忆接口
    2. 基础的记忆管理功能
    3. 性能监控
    4. 日志记录
    5. 错误处理
    """

    def __init__(self, config):
        """
        初始化记忆系统

        Args:
            config: 记忆配置
        """
        self.config = config
        self._stats = MemoryStats()
        self._is_initialized = False

        # 记忆管理策略
        self._max_entries = getattr(config, 'max_message_limit', 100)
        self._max_size = getattr(config, 'max_token_limit', 2000) * 4  # 估算字节大小
        self._enable_persistence = getattr(config, 'enable_persistence', False)

        super().__init__()
        self._initialize_memory()

    def _initialize_memory(self):
        """初始化记忆系统"""
        try:
            self.log_info(f"初始化记忆系统: {self.__class__.__name__}")
            self._setup_memory()
            self._is_initialized = True
            self.log_info(f"记忆系统初始化完成: {self.__class__.__name__}")
        except Exception as e:
            error_msg = f"记忆系统初始化失败: {str(e)}"
            self.log_error(error_msg)
            raise MemoryError(error_msg, memory_type=self.__class__.__name__)

    @abstractmethod
    def _setup_memory(self):
        """设置记忆系统（子类必须实现）"""
        pass

    @abstractmethod
    def add_memory(self, content: str, metadata: Dict[str, Any] = None) -> str:
        """
        添加记忆条目

        Args:
            content: 记忆内容
            metadata: 元数据

        Returns:
            str: 记忆条目ID
        """
        pass

    @abstractmethod
    def get_memory(self, entry_id: str = None, query: str = None) -> Optional[Union[MemoryEntry, List[MemoryEntry]]]:
        """
        获取记忆条目

        Args:
            entry_id: 记忆条目ID
            query: 查询字符串

        Returns:
            记忆条目或条目列表
        """
        pass

    @abstractmethod
    def update_memory(self, entry_id: str, content: str = None, metadata: Dict[str, Any] = None) -> bool:
        """
        更新记忆条目

        Args:
            entry_id: 记忆条目ID
            content: 新内容
            metadata: 新元数据

        Returns:
            bool: 是否更新成功
        """
        pass

    @abstractmethod
    def delete_memory(self, entry_id: str) -> bool:
        """
        删除记忆条目

        Args:
            entry_id: 记忆条目ID

        Returns:
            bool: 是否删除成功
        """
        pass

    @abstractmethod
    def clear_memory(self):
        """清空所有记忆"""
        pass

    @abstractmethod
    def search_memory(self, query: str, limit: int = 10) -> List[MemoryEntry]:
        """
        搜索记忆

        Args:
            query: 搜索查询
            limit: 返回结果数量限制

        Returns:
            List[MemoryEntry]: 匹配的记忆条目
        """
        pass

    def _update_stats(self, operation: str, entry: MemoryEntry = None):
        """更新统计信息"""
        self._stats.access_count += 1
        self._stats.last_access = datetime.now()

        if operation == "add" and entry:
            self._stats.total_entries += 1
            self._stats.total_size += len(str(entry.content).encode('utf-8'))

            if self._stats.oldest_entry is None or entry.timestamp < self._stats.oldest_entry:
                self._stats.oldest_entry = entry.timestamp
            if self._stats.newest_entry is None or entry.timestamp > self._stats.newest_entry:
                self._stats.newest_entry = entry.timestamp

            # 更新平均重要性
            if self._stats.total_entries > 0:
                current_total = self._stats.average_importance * (self._stats.total_entries - 1)
                self._stats.average_importance = (current_total + entry.importance) / self._stats.total_entries

        elif operation == "delete" and entry:
            self._stats.total_entries = max(0, self._stats.total_entries - 1)
            self._stats.total_size = max(0, self._stats.total_size - len(str(entry.content).encode('utf-8')))

    def _check_memory_constraints(self):
        """检查记忆约束并执行清理"""
        # 检查条目数量限制
        if self._max_entries > 0 and self._stats.total_entries > self._max_entries:
            self._cleanup_old_entries(count=self._stats.total_entries - self._max_entries)

        # 检查大小限制
        if self._max_size > 0 and self._stats.total_size > self._max_size:
            self._cleanup_by_size(target_size=self._max_size * 0.8)  # 清理到80%容量

    def _cleanup_old_entries(self, count: int):
        """清理旧条目（子类可重写）"""
        self.log_info(f"清理 {count} 个旧记忆条目")

    def _cleanup_by_size(self, target_size: int):
        """按大小清理记忆（子类可重写）"""
        self.log_info(f"清理记忆到目标大小: {target_size} 字节")

    def get_stats(self) -> MemoryStats:
        """获取记忆统计信息"""
        return self._stats

    def get_memory_info(self) -> Dict[str, Any]:
        """获取记忆系统信息"""
        return {
            'memory_type': self.__class__.__name__,
            'is_initialized': self._is_initialized,
            'config': {
                'max_entries': self._max_entries,
                'max_size': self._max_size,
                'enable_persistence': self._enable_persistence
            },
            'stats': {
                'total_entries': self._stats.total_entries,
                'total_size_bytes': self._stats.total_size,
                'oldest_entry': self._stats.oldest_entry.isoformat() if self._stats.oldest_entry else None,
                'newest_entry': self._stats.newest_entry.isoformat() if self._stats.newest_entry else None,
                'average_importance': self._stats.average_importance,
                'access_count': self._stats.access_count,
                'last_access': self._stats.last_access.isoformat() if self._stats.last_access else None
            },
            'utilization': {
                'entries_usage': self._stats.total_entries / self._max_entries if self._max_entries > 0 else 0,
                'size_usage': self._stats.total_size / self._max_size if self._max_size > 0 else 0
            }
        }

    def export_memory(self, format: str = "json") -> str:
        """
        导出记忆数据

        Args:
            format: 导出格式 (json, csv, txt)

        Returns:
            str: 导出的数据
        """
        try:
            if format.lower() == "json":
                return self._export_json()
            elif format.lower() == "csv":
                return self._export_csv()
            elif format.lower() == "txt":
                return self._export_txt()
            else:
                raise ValueError(f"不支持的导出格式: {format}")
        except Exception as e:
            raise MemoryError(f"记忆导出失败: {str(e)}", memory_type=self.__class__.__name__)

    def _export_json(self) -> str:
        """导出为JSON格式"""
        import json

        # 获取所有记忆条目
        all_entries = self.search_memory("", limit=self._stats.total_entries)

        export_data = {
            'export_info': {
                'memory_type': self.__class__.__name__,
                'export_time': datetime.now().isoformat(),
                'total_entries': len(all_entries)
            },
            'entries': []
        }

        for entry in all_entries:
            export_data['entries'].append({
                'entry_id': entry.entry_id,
                'content': entry.content,
                'timestamp': entry.timestamp.isoformat(),
                'metadata': entry.metadata,
                'importance': entry.importance
            })

        return json.dumps(export_data, indent=2, ensure_ascii=False)

    def _export_csv(self) -> str:
        """导出为CSV格式"""
        import csv
        import io

        # 获取所有记忆条目
        all_entries = self.search_memory("", limit=self._stats.total_entries)

        output = io.StringIO()
        writer = csv.writer(output)

        # 写入表头
        writer.writerow(['entry_id', 'timestamp', 'content', 'importance', 'metadata'])

        # 写入数据
        for entry in all_entries:
            writer.writerow([
                entry.entry_id,
                entry.timestamp.isoformat(),
                entry.content,
                entry.importance,
                str(entry.metadata)
            ])

        return output.getvalue()

    def _export_txt(self) -> str:
        """导出为文本格式"""
        # 获取所有记忆条目
        all_entries = self.search_memory("", limit=self._stats.total_entries)

        lines = []
        lines.append(f"记忆导出 - {self.__class__.__name__}")
        lines.append(f"导出时间: {datetime.now().isoformat()}")
        lines.append(f"总条目数: {len(all_entries)}")
        lines.append("=" * 50)

        for entry in all_entries:
            lines.append(f"ID: {entry.entry_id}")
            lines.append(f"时间: {entry.timestamp.isoformat()}")
            lines.append(f"重要性: {entry.importance}")
            lines.append(f"内容: {entry.content}")
            if entry.metadata:
                lines.append(f"元数据: {entry.metadata}")
            lines.append("-" * 30)

        return "\n".join(lines)

    def import_memory(self, data: str, format: str = "json") -> int:
        """
        导入记忆数据

        Args:
            data: 导入的数据
            format: 数据格式

        Returns:
            int: 导入的条目数量
        """
        try:
            if format.lower() == "json":
                return self._import_json(data)
            else:
                raise ValueError(f"不支持的导入格式: {format}")
        except Exception as e:
            raise MemoryError(f"记忆导入失败: {str(e)}", memory_type=self.__class__.__name__)

    def _import_json(self, data: str) -> int:
        """从JSON格式导入"""
        import json

        import_data = json.loads(data)
        entries = import_data.get('entries', [])

        imported_count = 0
        for entry_data in entries:
            try:
                entry = MemoryEntry(
                    content=entry_data['content'],
                    timestamp=datetime.fromisoformat(entry_data['timestamp']),
                    metadata=entry_data.get('metadata', {}),
                    entry_id=entry_data.get('entry_id', ''),
                    importance=entry_data.get('importance', 1.0)
                )
                self.add_memory(entry.content, entry.metadata)
                imported_count += 1
            except Exception as e:
                self.log_warning(f"导入记忆条目失败: {e}")

        self.log_info(f"成功导入 {imported_count} 个记忆条目")
        return imported_count

    def __len__(self) -> int:
        """返回记忆条目数量"""
        return self._stats.total_entries

    def __contains__(self, query: str) -> bool:
        """检查是否包含指定查询的记忆"""
        results = self.search_memory(query, limit=1)
        return len(results) > 0