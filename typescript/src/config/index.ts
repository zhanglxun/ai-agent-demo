/**
 * 配置管理模块
 * 使用Zod进行配置验证和管理
 */
import { z } from 'zod';
import dotenv from 'dotenv';

// 加载环境变量
dotenv.config();

// 配置schema
const configSchema = z.object({
  // LLM配置
  OPENAI_API_KEY: z.string().min(1, 'OpenAI API密钥不能为空'),
  ANTHROPIC_API_KEY: z.string().min(1, 'Anthropic API密钥不能为空'),
  GOOGLE_API_KEY: z.string().optional(),

  // 默认LLM配置
  DEFAULT_LLM: z.enum(['openai', 'anthropic', 'google']).default('openai'),
  DEFAULT_MODEL: z.string().default('gpt-4.1-2025-04-14'),

  // 数据库配置
  DATABASE_URL: z.string().default('postgresql://user:password@localhost:5432/ai_agent'),
  REDIS_URL: z.string().default('redis://localhost:6379/0'),

  // 第三方API配置
  SERPER_API_KEY: z.string().optional(),
  WEATHER_API_KEY: z.string().optional(),

  // Agent配置
  LOG_LEVEL: z.enum(['ERROR', 'WARN', 'INFO', 'DEBUG']).default('INFO'),
  MAX_STEPS: z.number().int().min(1).max(50).default(10),
  MEMORY_SIZE: z.number().int().min(10).max(1000).default(100),
  TEMPERATURE: z.number().min(0).max(2).default(0.7),

  // Node.js特定配置
  PORT: z.number().int().min(1000).max(65535).default(3000),
  HOST: z.string().default('localhost'),

  // 性能配置
  MAX_CONCURRENT_TOOLS: z.number().int().min(1).max(20).default(5),
  TIMEOUT: z.number().int().min(5).max(300).default(30),

  // 缓存配置
  CACHE_TTL: z.number().int().min(60).max(3600).default(300), // 5分钟
  ENABLE_CACHE: z.boolean().default(true),
});

// 解析和验证配置
const config = configSchema.parse({
  ...process.env,
  MAX_STEPS: process.env.MAX_STEPS ? parseInt(process.env.MAX_STEPS) : undefined,
  MEMORY_SIZE: process.env.MEMORY_SIZE ? parseInt(process.env.MEMORY_SIZE) : undefined,
  PORT: process.env.PORT ? parseInt(process.env.PORT) : undefined,
  TEMPERATURE: process.env.TEMPERATURE ? parseFloat(process.env.TEMPERATURE) : undefined,
  MAX_CONCURRENT_TOOLS: process.env.MAX_CONCURRENT_TOOLS ? parseInt(process.env.MAX_CONCURRENT_TOOLS) : undefined,
  TIMEOUT: process.env.TIMEOUT ? parseInt(process.env.TIMEOUT) : undefined,
  CACHE_TTL: process.env.CACHE_TTL ? parseInt(process.env.CACHE_TTL) : undefined,
  ENABLE_CACHE: process.env.ENABLE_CACHE === 'true'
});

export type Config = z.infer<typeof configSchema>;

export default config;