export declare enum MessageRole {
    SYSTEM = "system",
    USER = "user",
    ASSISTANT = "assistant",
    TOOL = "tool"
}
export declare enum MemoryType {
    SHORT_TERM = "short_term",
    LONG_TERM = "long_term",
    EPISODIC = "episodic"
}
export interface Message {
    role: MessageRole;
    content: string;
    timestamp: Date;
    tool_calls?: ToolCall[];
    tool_call_id?: string;
}
export interface ToolCall {
    tool: string;
    arguments: Record<string, any>;
}
export interface ToolResult {
    tool_name: string;
    success: boolean;
    result: any;
    error?: string;
    execution_time?: number;
}
export interface Memory {
    id: string;
    content: string;
    memory_type: MemoryType;
    importance: number;
    timestamp: Date;
    tags: string[];
}
export interface AgentState {
    messages: Message[];
    memory: Memory[];
    current_step: number;
    max_steps: number;
    is_completed: boolean;
    context: Record<string, any>;
}
export type LLMProvider = 'openai' | 'anthropic' | 'google';
export interface LLMConfig {
    provider: LLMProvider;
    model: string;
    temperature?: number;
    max_tokens?: number;
    api_key?: string;
}
export interface ToolParameter {
    type: string;
    description: string;
    enum?: string[];
    default?: any;
}
export interface ToolSchema {
    type: 'function';
    function: {
        name: string;
        description: string;
        parameters: {
            type: 'object';
            properties: Record<string, ToolParameter>;
            required: string[];
        };
    };
}
export interface SearchResult {
    title: string;
    link: string;
    snippet: string;
    position: number;
}
export interface WeatherInfo {
    city: string;
    temperature: string;
    humidity: string;
    weather: string;
    wind: string;
    update_time: string;
}
export type DateTimeResult = {
    timestamp: string;
    formatted: string;
    unix_timestamp: number;
} | string | {
    calculation: string;
};
export type TextProcessingResult = {
    characters: number;
    words: number;
    lines: number;
    spaces: number;
} | string | string[];
export declare class AgentError extends Error {
    code: string;
    details?: any | undefined;
    constructor(message: string, code: string, details?: any | undefined);
}
export declare enum LogLevel {
    ERROR = 0,
    WARN = 1,
    INFO = 2,
    DEBUG = 3
}
//# sourceMappingURL=types.d.ts.map