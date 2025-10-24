import { Message } from '../models/types';
interface ConsoleOutput {
    log(message?: any, ...optionalParams: any[]): void;
    info?(message?: any, ...optionalParams: any[]): void;
    warn?(message?: any, ...optionalParams: any[]): void;
    error?(message?: any, ...optionalParams: any[]): void;
}
export declare class AIAgent {
    private llm;
    private memoryManager;
    private tools;
    private state;
    private systemPrompt;
    constructor(llmProvider?: string, model?: string);
    private initializeTools;
    private getSystemPrompt;
    initialize(): Promise<void>;
    processMessage(userMessage: string, console?: ConsoleOutput): Promise<string>;
    private parseToolCalls;
    private parseJsonCodeBlock;
    private parseDirectJson;
    private parseToolMentions;
    private executeTools;
    private generateFinalResponse;
    getState(): Promise<{
        messages: Message[];
        current_step: number;
        max_steps: number;
        is_completed: boolean;
        memorySummary: any;
        availableTools: string[];
    }>;
    getMemorySummary(): Promise<any>;
    reset(): Promise<void>;
    addCustomTool(tool: any): Promise<void>;
    getAvailableTools(): string[];
}
export {};
//# sourceMappingURL=core.d.ts.map