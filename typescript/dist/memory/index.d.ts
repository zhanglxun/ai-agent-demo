import { Memory, MemoryType } from '../models/types';
export declare class MemoryManager {
    private shortTermMemory;
    private longTermMemory;
    private episodicMemory;
    private maxShortTermSize;
    constructor(maxShortTermSize?: number);
    addMemory(content: string, type: MemoryType, tags?: string[], importance?: number): Promise<void>;
    getContextWindow(): Promise<string>;
    compressMemory(): Promise<{
        totalShortTerm: number;
        totalLongTerm: number;
        totalEpisodic: number;
        recentThemes: Array<{
            name: string;
            count: number;
        }>;
        importantFacts: string[];
    }>;
    clearMemory(type?: MemoryType): Promise<void>;
    searchMemory(query: string, limit?: number): Promise<Memory[]>;
    private generateId;
    private extractTags;
    private extractImportantFacts;
    getMemoryStats(): {
        shortTerm: number;
        longTerm: number;
        episodic: number;
        total: number;
    };
}
//# sourceMappingURL=index.d.ts.map