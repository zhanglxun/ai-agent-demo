/**
 * LLM提供商实现
 * 支持OpenAI、Anthropic、Google等多种LLM服务
 */
import axios, { AxiosInstance } from 'axios';
import OpenAI from 'openai';
import Anthropic from '@anthropic-ai/sdk';
import { GoogleGenerativeAI } from '@google/generative-ai';

import { BaseLLM } from '../models/base';
import { Message, MessageRole, LLMProvider } from '../models/types';
import config from '../config';

// OpenAI LLM提供商
export class OpenAILLM extends BaseLLM {
  private client: OpenAI;
  private model: string;

  constructor(model?: string) {
    super();
    this.client = new OpenAI({ apiKey: config.OPENAI_API_KEY });
    this.model = model || config.DEFAULT_MODEL; // 使用配置文件中的默认模型
  }

  async chat(messages: Message[], options: any = {}): Promise<string> {
    try {
      const openaiMessages = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      const response = await this.client.chat.completions.create({
        model: this.model,
        messages: openaiMessages,
        temperature: options.temperature ?? config.TEMPERATURE,
        max_tokens: options.max_tokens ?? 2000,
        ...options
      });

      return response.choices[0]?.message?.content || '';
    } catch (error: any) {
      throw new Error(`OpenAI API调用失败: ${error.message}`);
    }
  }

  async getEmbedding(text: string): Promise<number[]> {
    try {
      const response = await this.client.embeddings.create({
        model: 'text-embedding-ada-002',
        input: text
      });
      return response.data[0]?.embedding || [];
    } catch (error: any) {
      throw new Error(`OpenAI嵌入获取失败: ${error.message}`);
    }
  }
}

// Anthropic Claude LLM提供商
export class AnthropicLLM extends BaseLLM {
  private client: Anthropic;
  private model: string;

  constructor(model: string = 'claude-3-sonnet-20240229') {
    super();
    this.client = new Anthropic({ apiKey: config.ANTHROPIC_API_KEY });
    this.model = model;
  }

  async chat(messages: Message[], options: any = {}): Promise<string> {
    try {
      let systemMessage = '';
      const userMessages: any[] = [];

      for (const msg of messages) {
        if (msg.role === MessageRole.SYSTEM) {
          systemMessage = msg.content;
        } else {
          userMessages.push({
            role: msg.role === MessageRole.USER ? 'user' : 'assistant',
            content: msg.content
          });
        }
      }

      const response = await (this.client as any).messages.create({
        model: this.model,
        max_tokens: options.max_tokens ?? 2000,
        temperature: options.temperature ?? config.TEMPERATURE,
        system: systemMessage,
        messages: userMessages
      });

      // 处理Anthropic API响应
      const content = response.content[0];
      return content?.type === 'text' ? (content as any).text : '';
    } catch (error: any) {
      throw new Error(`Anthropic API调用失败: ${error.message}`);
    }
  }

  async getEmbedding(text: string): Promise<number[]> {
    // Anthropic暂不提供嵌入API，使用OpenAI替代
    const openaiLLM = new OpenAILLM();
    return openaiLLM.getEmbedding(text);
  }
}

// Google Gemini LLM提供商
export class GoogleLLM extends BaseLLM {
  private client: GoogleGenerativeAI;
  private model: string;
  private axios: AxiosInstance;

  constructor(model: string = 'gemini-pro') {
    super();
    if (!config.GOOGLE_API_KEY) {
      throw new Error('Google API Key未配置');
    }
    this.client = new GoogleGenerativeAI(config.GOOGLE_API_KEY);
    this.model = model;
    this.axios = axios.create({
      baseURL: 'https://generativelanguage.googleapis.com/v1beta',
      timeout: 30000
    });
  }

  async chat(messages: Message[], options: any = {}): Promise<string> {
    try {
      const contents = messages
        .filter(msg => msg.role !== MessageRole.SYSTEM)
        .map(msg => ({
          role: msg.role === MessageRole.USER ? 'user' : 'model',
          parts: [{ text: msg.content }]
        }));

      const systemInstruction = messages
        .find(msg => msg.role === MessageRole.SYSTEM)?.content;

      const payload: any = {
        contents,
        generationConfig: {
          temperature: options.temperature ?? config.TEMPERATURE,
          maxOutputTokens: options.max_tokens ?? 2000,
        }
      };

      if (systemInstruction) {
        payload.systemInstruction = systemInstruction;
      }

      const url = `/models/${this.model}:generateContent?key=${config.GOOGLE_API_KEY}`;
      const response = await this.axios.post(url, payload);

      return response.data.candidates[0]?.content?.parts[0]?.text || '';
    } catch (error: any) {
      throw new Error(`Google Gemini API调用失败: ${error.message}`);
    }
  }

  async getEmbedding(text: string): Promise<number[]> {
    // Google嵌入API实现
    const openaiLLM = new OpenAILLM();
    return openaiLLM.getEmbedding(text);
  }
}

// LLM工厂类
export class LLMFactory {
  static createLLM(provider?: LLMProvider, model?: string): BaseLLM {
    const selectedProvider = provider || config.DEFAULT_LLM;
    const selectedModel = model || config.DEFAULT_MODEL;

    switch (selectedProvider) {
      case 'openai':
        return new OpenAILLM(selectedModel);
      case 'anthropic':
        return new AnthropicLLM(selectedModel);
      case 'google':
        if (!config.GOOGLE_API_KEY) {
          throw new Error('Google API Key未配置');
        }
        return new GoogleLLM(selectedModel);
      default:
        throw new Error(`不支持的LLM提供商: ${selectedProvider}`);
    }
  }

  static getSupportedProviders(): LLMProvider[] {
    const providers: LLMProvider[] = ['openai', 'anthropic'];
    if (config.GOOGLE_API_KEY) {
      providers.push('google');
    }
    return providers;
  }

  static getRecommendedModels(): Record<LLMProvider, string[]> {
    return {
      openai: ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo'],
      anthropic: ['claude-3-sonnet-20240229', 'claude-3-opus-20240229', 'claude-3-haiku-20240307'],
      google: ['gemini-pro', 'gemini-pro-vision']
    };
  }
}