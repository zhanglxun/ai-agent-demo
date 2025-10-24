import { BaseLLM } from '../models/base';
import { Message, LLMProvider } from '../models/types';
export declare class OpenAILLM extends BaseLLM {
    private client;
    private model;
    constructor(model?: string);
    chat(messages: Message[], options?: any): Promise<string>;
    getEmbedding(text: string): Promise<number[]>;
}
export declare class AnthropicLLM extends BaseLLM {
    private client;
    private model;
    constructor(model?: string);
    chat(messages: Message[], options?: any): Promise<string>;
    getEmbedding(text: string): Promise<number[]>;
}
export declare class GoogleLLM extends BaseLLM {
    private client;
    private model;
    private axios;
    constructor(model?: string);
    chat(messages: Message[], options?: any): Promise<string>;
    getEmbedding(text: string): Promise<number[]>;
}
export declare class LLMFactory {
    static createLLM(provider?: LLMProvider, model?: string): BaseLLM;
    static getSupportedProviders(): LLMProvider[];
    static getRecommendedModels(): Record<LLMProvider, string[]>;
}
//# sourceMappingURL=providers.d.ts.map