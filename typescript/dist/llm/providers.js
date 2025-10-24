"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.LLMFactory = exports.GoogleLLM = exports.AnthropicLLM = exports.OpenAILLM = void 0;
const axios_1 = __importDefault(require("axios"));
const openai_1 = __importDefault(require("openai"));
const sdk_1 = __importDefault(require("@anthropic-ai/sdk"));
const generative_ai_1 = require("@google/generative-ai");
const base_1 = require("../models/base");
const types_1 = require("../models/types");
const config_1 = __importDefault(require("../config"));
class OpenAILLM extends base_1.BaseLLM {
    client;
    model;
    constructor(model) {
        super();
        this.client = new openai_1.default({ apiKey: config_1.default.OPENAI_API_KEY });
        this.model = model || config_1.default.DEFAULT_MODEL;
    }
    async chat(messages, options = {}) {
        try {
            const openaiMessages = messages.map(msg => ({
                role: msg.role,
                content: msg.content
            }));
            const response = await this.client.chat.completions.create({
                model: this.model,
                messages: openaiMessages,
                temperature: options.temperature ?? config_1.default.TEMPERATURE,
                max_tokens: options.max_tokens ?? 2000,
                ...options
            });
            return response.choices[0]?.message?.content || '';
        }
        catch (error) {
            throw new Error(`OpenAI API调用失败: ${error.message}`);
        }
    }
    async getEmbedding(text) {
        try {
            const response = await this.client.embeddings.create({
                model: 'text-embedding-ada-002',
                input: text
            });
            return response.data[0]?.embedding || [];
        }
        catch (error) {
            throw new Error(`OpenAI嵌入获取失败: ${error.message}`);
        }
    }
}
exports.OpenAILLM = OpenAILLM;
class AnthropicLLM extends base_1.BaseLLM {
    client;
    model;
    constructor(model = 'claude-3-sonnet-20240229') {
        super();
        this.client = new sdk_1.default({ apiKey: config_1.default.ANTHROPIC_API_KEY });
        this.model = model;
    }
    async chat(messages, options = {}) {
        try {
            let systemMessage = '';
            const userMessages = [];
            for (const msg of messages) {
                if (msg.role === types_1.MessageRole.SYSTEM) {
                    systemMessage = msg.content;
                }
                else {
                    userMessages.push({
                        role: msg.role === types_1.MessageRole.USER ? 'user' : 'assistant',
                        content: msg.content
                    });
                }
            }
            const response = await this.client.messages.create({
                model: this.model,
                max_tokens: options.max_tokens ?? 2000,
                temperature: options.temperature ?? config_1.default.TEMPERATURE,
                system: systemMessage,
                messages: userMessages
            });
            const content = response.content[0];
            return content?.type === 'text' ? content.text : '';
        }
        catch (error) {
            throw new Error(`Anthropic API调用失败: ${error.message}`);
        }
    }
    async getEmbedding(text) {
        const openaiLLM = new OpenAILLM();
        return openaiLLM.getEmbedding(text);
    }
}
exports.AnthropicLLM = AnthropicLLM;
class GoogleLLM extends base_1.BaseLLM {
    client;
    model;
    axios;
    constructor(model = 'gemini-pro') {
        super();
        if (!config_1.default.GOOGLE_API_KEY) {
            throw new Error('Google API Key未配置');
        }
        this.client = new generative_ai_1.GoogleGenerativeAI(config_1.default.GOOGLE_API_KEY);
        this.model = model;
        this.axios = axios_1.default.create({
            baseURL: 'https://generativelanguage.googleapis.com/v1beta',
            timeout: 30000
        });
    }
    async chat(messages, options = {}) {
        try {
            const contents = messages
                .filter(msg => msg.role !== types_1.MessageRole.SYSTEM)
                .map(msg => ({
                role: msg.role === types_1.MessageRole.USER ? 'user' : 'model',
                parts: [{ text: msg.content }]
            }));
            const systemInstruction = messages
                .find(msg => msg.role === types_1.MessageRole.SYSTEM)?.content;
            const payload = {
                contents,
                generationConfig: {
                    temperature: options.temperature ?? config_1.default.TEMPERATURE,
                    maxOutputTokens: options.max_tokens ?? 2000,
                }
            };
            if (systemInstruction) {
                payload.systemInstruction = systemInstruction;
            }
            const url = `/models/${this.model}:generateContent?key=${config_1.default.GOOGLE_API_KEY}`;
            const response = await this.axios.post(url, payload);
            return response.data.candidates[0]?.content?.parts[0]?.text || '';
        }
        catch (error) {
            throw new Error(`Google Gemini API调用失败: ${error.message}`);
        }
    }
    async getEmbedding(text) {
        const openaiLLM = new OpenAILLM();
        return openaiLLM.getEmbedding(text);
    }
}
exports.GoogleLLM = GoogleLLM;
class LLMFactory {
    static createLLM(provider, model) {
        const selectedProvider = provider || config_1.default.DEFAULT_LLM;
        const selectedModel = model || config_1.default.DEFAULT_MODEL;
        switch (selectedProvider) {
            case 'openai':
                return new OpenAILLM(selectedModel);
            case 'anthropic':
                return new AnthropicLLM(selectedModel);
            case 'google':
                if (!config_1.default.GOOGLE_API_KEY) {
                    throw new Error('Google API Key未配置');
                }
                return new GoogleLLM(selectedModel);
            default:
                throw new Error(`不支持的LLM提供商: ${selectedProvider}`);
        }
    }
    static getSupportedProviders() {
        const providers = ['openai', 'anthropic'];
        if (config_1.default.GOOGLE_API_KEY) {
            providers.push('google');
        }
        return providers;
    }
    static getRecommendedModels() {
        return {
            openai: ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo'],
            anthropic: ['claude-3-sonnet-20240229', 'claude-3-opus-20240229', 'claude-3-haiku-20240307'],
            google: ['gemini-pro', 'gemini-pro-vision']
        };
    }
}
exports.LLMFactory = LLMFactory;
//# sourceMappingURL=providers.js.map