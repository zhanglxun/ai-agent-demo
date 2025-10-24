/**
 * 记忆管理模块
 * 实现短期记忆、长期记忆和情景记忆的管理
 */
import { Memory, MemoryType } from '../models/types';

// 记忆管理器类
export class MemoryManager {
  private shortTermMemory: Memory[] = [];
  private longTermMemory: Memory[] = [];
  private episodicMemory: Memory[] = [];
  private maxShortTermSize: number = 100;

  constructor(maxShortTermSize: number = 100) {
    this.maxShortTermSize = maxShortTermSize;
  }

  // 添加记忆
  async addMemory(
    content: string,
    type: MemoryType,
    tags: string[] = [],
    importance: number = 1.0
  ): Promise<void> {
    const memory: Memory = {
      id: this.generateId(),
      content,
      memory_type: type,
      importance,
      timestamp: new Date(),
      tags
    };

    switch (type) {
      case MemoryType.SHORT_TERM:
        this.shortTermMemory.push(memory);
        if (this.shortTermMemory.length > this.maxShortTermSize) {
          // 将最旧的短期记忆转移到长期记忆
          const oldestMemory = this.shortTermMemory.shift();
          if (oldestMemory && oldestMemory.importance > 0.5) {
            oldestMemory.memory_type = MemoryType.LONG_TERM;
            this.longTermMemory.push(oldestMemory);
          }
        }
        break;

      case MemoryType.LONG_TERM:
        this.longTermMemory.push(memory);
        break;

      case MemoryType.EPISODIC:
        this.episodicMemory.push(memory);
        break;
    }
  }

  // 获取上下文窗口
  async getContextWindow(): Promise<string> {
    const recentMemories = [
      ...this.shortTermMemory.slice(-10),
      ...this.episodicMemory.slice(-5)
    ];

    if (recentMemories.length === 0) {
      return '暂无相关记忆';
    }

    return recentMemories
      .map(memory => `[${memory.memory_type}] ${memory.content}`)
      .join('\n');
  }

  // 压缩记忆
  async compressMemory(): Promise<{
    totalShortTerm: number;
    totalLongTerm: number;
    totalEpisodic: number;
    recentThemes: Array<{ name: string; count: number }>;
    importantFacts: string[];
  }> {
    const totalShortTerm = this.shortTermMemory.length;
    const totalLongTerm = this.longTermMemory.length;
    const totalEpisodic = this.episodicMemory.length;

    // 分析最近主题
    const allTags = this.extractTags();
    const recentThemes = Object.entries(allTags)
      .map(([name, count]) => ({ name, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, 5);

    // 提取重要事实
    const importantFacts = this.extractImportantFacts();

    return {
      totalShortTerm,
      totalLongTerm,
      totalEpisodic,
      recentThemes,
      importantFacts
    };
  }

  // 清空指定类型的记忆
  async clearMemory(type?: MemoryType): Promise<void> {
    if (!type) {
      this.shortTermMemory = [];
      this.longTermMemory = [];
      this.episodicMemory = [];
    } else {
      switch (type) {
        case MemoryType.SHORT_TERM:
          this.shortTermMemory = [];
          break;
        case MemoryType.LONG_TERM:
          this.longTermMemory = [];
          break;
        case MemoryType.EPISODIC:
          this.episodicMemory = [];
          break;
      }
    }
  }

  // 搜索记忆
  async searchMemory(query: string, limit: number = 10): Promise<Memory[]> {
    const allMemories = [
      ...this.shortTermMemory,
      ...this.longTermMemory,
      ...this.episodicMemory
    ];

    const queryLower = query.toLowerCase();
    const relevantMemories = allMemories
      .filter(memory =>
        memory.content.toLowerCase().includes(queryLower) ||
        memory.tags.some(tag => tag.toLowerCase().includes(queryLower))
      )
      .sort((a, b) => b.importance - a.importance)
      .slice(0, limit);

    return relevantMemories;
  }

  // 生成唯一ID
  private generateId(): string {
    return `memory_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  // 提取标签统计
  private extractTags(): Record<string, number> {
    const tagCounts: Record<string, number> = {};

    const allMemories = [
      ...this.shortTermMemory,
      ...this.longTermMemory,
      ...this.episodicMemory
    ];

    allMemories.forEach(memory => {
      memory.tags.forEach(tag => {
        tagCounts[tag] = (tagCounts[tag] || 0) + 1;
      });
    });

    return tagCounts;
  }

  // 提取重要事实
  private extractImportantFacts(): string[] {
    const allMemories = [
      ...this.longTermMemory,
      ...this.shortTermMemory.filter(m => m.importance > 0.7)
    ];

    return allMemories
      .sort((a, b) => b.importance - a.importance)
      .slice(0, 5)
      .map(memory => memory.content);
  }

  // 获取记忆统计
  getMemoryStats(): {
    shortTerm: number;
    longTerm: number;
    episodic: number;
    total: number;
  } {
    return {
      shortTerm: this.shortTermMemory.length,
      longTerm: this.longTermMemory.length,
      episodic: this.episodicMemory.length,
      total: this.shortTermMemory.length + this.longTermMemory.length + this.episodicMemory.length
    };
  }
}