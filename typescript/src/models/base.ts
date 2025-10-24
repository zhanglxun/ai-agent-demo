/**
 * 基础抽象类定义
 */
import { Message, ToolResult, ToolCall } from './types';

// LLM接口基类
export abstract class BaseLLM {
  abstract chat(messages: Message[], options?: any): Promise<string>;
  abstract getEmbedding(text: string): Promise<number[]>;
}

// 工具接口基类
export abstract class BaseTool {
  abstract name: string;
  abstract description: string;
  abstract parameters: any;

  abstract execute(args: any): Promise<ToolResult>;

  toOpenAISchema(): any {
    return {
      type: 'function',
      function: {
        name: this.name,
        description: this.description,
        parameters: this.parameters
      }
    };
  }
}

// 记忆存储接口
export interface MemoryStorage {
  save(memory: any): Promise<void>;
  retrieve(query: string, limit?: number): Promise<any[]>;
  clear(): Promise<void>;
}

// 日志记录器接口
export interface Logger {
  error(message: string, error?: Error): void;
  warn(message: string): void;
  info(message: string): void;
  debug(message: string): void;
}

// 配置管理器接口
export interface ConfigManager {
  get(key: string): any;
  set(key: string, value: any): void;
  validate(): boolean;
}

// 事件发射器接口
export interface EventEmitter {
  on(event: string, listener: (...args: any[]) => void): void;
  emit(event: string, ...args: any[]): void;
  off(event: string, listener: (...args: any[]) => void): void;
}