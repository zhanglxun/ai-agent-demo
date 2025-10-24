"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.MemoryManager = void 0;
const types_1 = require("../models/types");
class MemoryManager {
    shortTermMemory = [];
    longTermMemory = [];
    episodicMemory = [];
    maxShortTermSize = 100;
    constructor(maxShortTermSize = 100) {
        this.maxShortTermSize = maxShortTermSize;
    }
    async addMemory(content, type, tags = [], importance = 1.0) {
        const memory = {
            id: this.generateId(),
            content,
            memory_type: type,
            importance,
            timestamp: new Date(),
            tags
        };
        switch (type) {
            case types_1.MemoryType.SHORT_TERM:
                this.shortTermMemory.push(memory);
                if (this.shortTermMemory.length > this.maxShortTermSize) {
                    const oldestMemory = this.shortTermMemory.shift();
                    if (oldestMemory && oldestMemory.importance > 0.5) {
                        oldestMemory.memory_type = types_1.MemoryType.LONG_TERM;
                        this.longTermMemory.push(oldestMemory);
                    }
                }
                break;
            case types_1.MemoryType.LONG_TERM:
                this.longTermMemory.push(memory);
                break;
            case types_1.MemoryType.EPISODIC:
                this.episodicMemory.push(memory);
                break;
        }
    }
    async getContextWindow() {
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
    async compressMemory() {
        const totalShortTerm = this.shortTermMemory.length;
        const totalLongTerm = this.longTermMemory.length;
        const totalEpisodic = this.episodicMemory.length;
        const allTags = this.extractTags();
        const recentThemes = Object.entries(allTags)
            .map(([name, count]) => ({ name, count }))
            .sort((a, b) => b.count - a.count)
            .slice(0, 5);
        const importantFacts = this.extractImportantFacts();
        return {
            totalShortTerm,
            totalLongTerm,
            totalEpisodic,
            recentThemes,
            importantFacts
        };
    }
    async clearMemory(type) {
        if (!type) {
            this.shortTermMemory = [];
            this.longTermMemory = [];
            this.episodicMemory = [];
        }
        else {
            switch (type) {
                case types_1.MemoryType.SHORT_TERM:
                    this.shortTermMemory = [];
                    break;
                case types_1.MemoryType.LONG_TERM:
                    this.longTermMemory = [];
                    break;
                case types_1.MemoryType.EPISODIC:
                    this.episodicMemory = [];
                    break;
            }
        }
    }
    async searchMemory(query, limit = 10) {
        const allMemories = [
            ...this.shortTermMemory,
            ...this.longTermMemory,
            ...this.episodicMemory
        ];
        const queryLower = query.toLowerCase();
        const relevantMemories = allMemories
            .filter(memory => memory.content.toLowerCase().includes(queryLower) ||
            memory.tags.some(tag => tag.toLowerCase().includes(queryLower)))
            .sort((a, b) => b.importance - a.importance)
            .slice(0, limit);
        return relevantMemories;
    }
    generateId() {
        return `memory_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    }
    extractTags() {
        const tagCounts = {};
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
    extractImportantFacts() {
        const allMemories = [
            ...this.longTermMemory,
            ...this.shortTermMemory.filter(m => m.importance > 0.7)
        ];
        return allMemories
            .sort((a, b) => b.importance - a.importance)
            .slice(0, 5)
            .map(memory => memory.content);
    }
    getMemoryStats() {
        return {
            shortTerm: this.shortTermMemory.length,
            longTerm: this.longTermMemory.length,
            episodic: this.episodicMemory.length,
            total: this.shortTermMemory.length + this.longTermMemory.length + this.episodicMemory.length
        };
    }
}
exports.MemoryManager = MemoryManager;
//# sourceMappingURL=index.js.map