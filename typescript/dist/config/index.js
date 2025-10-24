"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const zod_1 = require("zod");
const dotenv_1 = __importDefault(require("dotenv"));
dotenv_1.default.config();
const configSchema = zod_1.z.object({
    OPENAI_API_KEY: zod_1.z.string().min(1, 'OpenAI API密钥不能为空'),
    ANTHROPIC_API_KEY: zod_1.z.string().min(1, 'Anthropic API密钥不能为空'),
    GOOGLE_API_KEY: zod_1.z.string().optional(),
    DEFAULT_LLM: zod_1.z.enum(['openai', 'anthropic', 'google']).default('openai'),
    DEFAULT_MODEL: zod_1.z.string().default('gpt-4.1-2025-04-14'),
    DATABASE_URL: zod_1.z.string().default('postgresql://user:password@localhost:5432/ai_agent'),
    REDIS_URL: zod_1.z.string().default('redis://localhost:6379/0'),
    SERPER_API_KEY: zod_1.z.string().optional(),
    WEATHER_API_KEY: zod_1.z.string().optional(),
    LOG_LEVEL: zod_1.z.enum(['ERROR', 'WARN', 'INFO', 'DEBUG']).default('INFO'),
    MAX_STEPS: zod_1.z.number().int().min(1).max(50).default(10),
    MEMORY_SIZE: zod_1.z.number().int().min(10).max(1000).default(100),
    TEMPERATURE: zod_1.z.number().min(0).max(2).default(0.7),
    PORT: zod_1.z.number().int().min(1000).max(65535).default(3000),
    HOST: zod_1.z.string().default('localhost'),
    MAX_CONCURRENT_TOOLS: zod_1.z.number().int().min(1).max(20).default(5),
    TIMEOUT: zod_1.z.number().int().min(5).max(300).default(30),
    CACHE_TTL: zod_1.z.number().int().min(60).max(3600).default(300),
    ENABLE_CACHE: zod_1.z.boolean().default(true),
});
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
exports.default = config;
//# sourceMappingURL=index.js.map