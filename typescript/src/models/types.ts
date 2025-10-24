/**
 * 基础数据类型定义
 */

// 消息角色枚举
export enum MessageRole {
  SYSTEM = 'system',
  USER = 'user',
  ASSISTANT = 'assistant',
  TOOL = 'tool'
}

// 记忆类型枚举
export enum MemoryType {
  SHORT_TERM = 'short_term',
  LONG_TERM = 'long_term',
  EPISODIC = 'episodic'
}

// 消息接口
export interface Message {
  role: MessageRole;
  content: string;
  timestamp: Date;
  tool_calls?: ToolCall[];
  tool_call_id?: string;
}

// 工具调用接口
export interface ToolCall {
  tool: string;
  arguments: Record<string, any>;
}

// 工具执行结果接口
export interface ToolResult {
  tool_name: string;
  success: boolean;
  result: any;
  error?: string;
  execution_time?: number; // 改为可选字段，避免验证错误
}

// 记忆接口
export interface Memory {
  id: string;
  content: string;
  memory_type: MemoryType;
  importance: number; // 0.0 - 1.0
  timestamp: Date;
  tags: string[];
}

// Agent状态接口
export interface AgentState {
  messages: Message[];
  memory: Memory[];
  current_step: number;
  max_steps: number;
  is_completed: boolean;
  context: Record<string, any>;
}

// LLM提供商类型
export type LLMProvider = 'openai' | 'anthropic' | 'google';

// LLM配置接口
export interface LLMConfig {
  provider: LLMProvider;
  model: string;
  temperature?: number;
  max_tokens?: number;
  api_key?: string;
}

// 工具参数schema
export interface ToolParameter {
  type: string;
  description: string;
  enum?: string[];
  default?: any;
}

// 工具schema接口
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

// 搜索结果接口
export interface SearchResult {
  title: string;
  link: string;
  snippet: string;
  position: number;
}

// 天气信息接口
export interface WeatherInfo {
  city: string;
  temperature: string;
  humidity: string;
  weather: string;
  wind: string;
  update_time: string;
}

// 日期时间操作结果
export type DateTimeResult = {
  timestamp: string;
  formatted: string;
  unix_timestamp: number;
} | string | {
  calculation: string;
};

// 文本处理结果
export type TextProcessingResult = {
  characters: number;
  words: number;
  lines: number;
  spaces: number;
} | string | string[];

// 错误类型
export class AgentError extends Error {
  constructor(
    message: string,
    public code: string,
    public details?: any
  ) {
    super(message);
    this.name = 'AgentError';
  }
}

// 日志级别
export enum LogLevel {
  ERROR = 0,
  WARN = 1,
  INFO = 2,
  DEBUG = 3
}