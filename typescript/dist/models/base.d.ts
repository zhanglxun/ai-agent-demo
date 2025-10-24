import { Message, ToolResult } from './types';
export declare abstract class BaseLLM {
    abstract chat(messages: Message[], options?: any): Promise<string>;
    abstract getEmbedding(text: string): Promise<number[]>;
}
export declare abstract class BaseTool {
    abstract name: string;
    abstract description: string;
    abstract parameters: any;
    abstract execute(args: any): Promise<ToolResult>;
    toOpenAISchema(): any;
}
export interface MemoryStorage {
    save(memory: any): Promise<void>;
    retrieve(query: string, limit?: number): Promise<any[]>;
    clear(): Promise<void>;
}
export interface Logger {
    error(message: string, error?: Error): void;
    warn(message: string): void;
    info(message: string): void;
    debug(message: string): void;
}
export interface ConfigManager {
    get(key: string): any;
    set(key: string, value: any): void;
    validate(): boolean;
}
export interface EventEmitter {
    on(event: string, listener: (...args: any[]) => void): void;
    emit(event: string, ...args: any[]): void;
    off(event: string, listener: (...args: any[]) => void): void;
}
//# sourceMappingURL=base.d.ts.map