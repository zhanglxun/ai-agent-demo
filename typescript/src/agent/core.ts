/**
 * AI Agent核心实现
 * 包含规划、执行、记忆管理等核心功能
 */
import { BaseLLM } from '../models/base';
import { Message, MessageRole, ToolResult, ToolCall, AgentState, MemoryType } from '../models/types';
import { LLMFactory } from '../llm/providers';
import { MemoryManager } from '../memory';
import {
  CalculatorTool,
  WebSearchTool,
  WeatherTool,
  DateTimeTool,
  TextProcessingTool
} from '../tools';
import config from '../config';

// Console接口定义（用于输出推理过程）
interface ConsoleOutput {
  log(message?: any, ...optionalParams: any[]): void;
  info?(message?: any, ...optionalParams: any[]): void;
  warn?(message?: any, ...optionalParams: any[]): void;
  error?(message?: any, ...optionalParams: any[]): void;
}

//注释：AI Agent核心实现，包含规划、执行、记忆管理等核心功能
export class AIAgent {
  private llm: BaseLLM;
  private memoryManager: MemoryManager;
  private tools: Map<string, any> = new Map();
  private state: AgentState;
  private systemPrompt: string;

  constructor(llmProvider?: string, model?: string) {
    // 初始化LLM
    this.llm = LLMFactory.createLLM(llmProvider as any, model);

    // 初始化记忆管理器
    this.memoryManager = new MemoryManager(config.MEMORY_SIZE);

    // 初始化工具集
    this.initializeTools();

    // 初始化Agent状态
    this.state = {
      messages: [],
      memory: [],
      current_step: 0,
      max_steps: config.MAX_STEPS,
      is_completed: false,
      context: {}
    };

    // 系统提示词
    this.systemPrompt = this.getSystemPrompt();
  }

  // 初始化工具
  private initializeTools(): void {
    this.tools.set('calculator', new CalculatorTool());
    this.tools.set('web_search', new WebSearchTool());
    this.tools.set('weather', new WeatherTool());
    this.tools.set('datetime', new DateTimeTool());
    this.tools.set('text_processing', new TextProcessingTool());
  }

  // 获取系统提示词
  private getSystemPrompt(): string {
    return `
你是一个智能AI助手，可以帮助用户完成各种任务。

你的能力包括：
- 使用计算器进行数学计算
- 搜索网络信息
- 查询天气信息
- 处理日期时间
- 文本处理和分析

当前配置：
- 最大执行步骤：${config.MAX_STEPS}
- 支持的工具：${Array.from(this.tools.keys())}

## 工具使用指南

当你需要使用工具时，请按以下格式输出：

\`\`\`json
{
    "tool_calls": [
        {
            "tool": "工具名称",
            "arguments": {
                "参数名": "参数值"
            }
        }
    ]
}
\`\`\`

## 可用工具详情

1. **calculator** - 数学计算
   - 参数：expression (要计算的数学表达式)
   - 例如：{"tool": "calculator", "arguments": {"expression": "2+3*4"}}

2. **weather** - 天气查询
   - 参数：city (城市名称)
   - 例如：{"tool": "weather", "arguments": {"city": "北京"}}

3. **datetime** - 日期时间
   - 参数：operation ("current", "format", "calculate")
   - 例如：{"tool": "datetime", "arguments": {"operation": "current"}}

4. **text_processing** - 文本处理
   - 参数：text, operation ("count", "upper", "lower", "reverse", "extract_urls")
   - 例如：{"tool": "text_processing", "arguments": {"text": "Hello", "operation": "count"}}

5. **web_search** - 网络搜索
   - 参数：query, num_results (可选)
   - 例如：{"tool": "web_search", "arguments": {"query": "Python教程"}}

请根据用户需求选择合适的工具，提供准确和有用的回答。如果需要多个步骤，请按逻辑顺序执行。
`;
  }

  // 初始化Agent
  async initialize(): Promise<void> {
    // 可以在这里执行一些初始化逻辑
    console.log(`🧠 LLM提供商: ${config.DEFAULT_LLM}`);
    console.log(`📝 记忆容量: ${config.MEMORY_SIZE}`);
  }

  // 处理用户消息
  async processMessage(userMessage: string, console?: ConsoleOutput): Promise<string> {
    try {
      if (console) {
        console.log(`\n🧠 [推理阶段] AI Agent正在分析用户需求...`);
      }

      // 添加用户消息到状态
      const userMsg: Message = {
        role: MessageRole.USER,
        content: userMessage,
        timestamp: new Date()
      };
      this.state.messages.push(userMsg);

      // 获取上下文
      const context = await this.memoryManager.getContextWindow();

      // 构建完整提示词
      const messages: Message[] = [
        {
          role: MessageRole.SYSTEM,
          content: this.systemPrompt,
          timestamp: new Date()
        },
        {
          role: MessageRole.USER,
          content: `
用户问题：${userMessage}

相关上下文：
${context}

请分析用户需求并选择合适的工具来回答问题。如果不需要使用工具，请直接回答。
          `,
          timestamp: new Date()
        }
      ];

      if (console) {
        console.log('  📝 正在生成工具调用计划...');
      }

      // 获取LLM响应
      const response = await this.llm.chat(messages);

      if (console) {
        console.log(`  🤖 LLM思考过程: ${response.substring(0, 150)}...`);
      }

      // 解析是否需要使用工具
      const toolCalls = this.parseToolCalls(response);

      if (toolCalls.length > 0) {
        if (console) {
          console.log(`  🎯 识别到 ${toolCalls.length} 个工具调用需求`);
        }

        // 执行工具调用
        const toolResults = await this.executeTools(toolCalls, console);

        // 基于工具结果生成最终回答
        if (console) {
          console.log('📝 [生成回答] 基于工具执行结果生成最终回答...');
        }

        const finalResponse = await this.generateFinalResponse(
          userMessage,
          toolCalls,
          toolResults
        );

        // 添加助手响应到状态
        const assistantMsg: Message = {
          role: MessageRole.ASSISTANT,
          content: finalResponse,
          timestamp: new Date()
        };
        this.state.messages.push(assistantMsg);

        return finalResponse;
      } else {
        if (console) {
          console.log('  💬 直接回答，无需使用工具');
        }

        // 直接返回LLM响应
        const assistantMsg: Message = {
          role: MessageRole.ASSISTANT,
          content: response,
          timestamp: new Date()
        };
        this.state.messages.push(assistantMsg);

        return response;
      }
    } catch (error) {
      const errorMsg = `处理消息时发生错误：${error instanceof Error ? error.message : String(error)}`;
      if (console && console.error) {
        console.error(`❌ 处理失败: ${errorMsg}`);
      }
      return errorMsg;
    }
  }

  // 解析工具调用
  private parseToolCalls(response: string): ToolCall[] {
    const toolCalls: ToolCall[] = [];

    // 尝试多种解析方式
    const parsingMethods = [
      this.parseJsonCodeBlock.bind(this),
      this.parseDirectJson.bind(this),
      this.parseToolMentions.bind(this)
    ];

    for (const method of parsingMethods) {
      try {
        const calls = method(response);
        if (calls.length > 0) {
          return calls;
        }
      } catch (error) {
        console.debug(`解析方法失败: ${error}`);
        continue;
      }
    }

    return toolCalls;
  }

  // 解析JSON代码块
  private parseJsonCodeBlock(response: string): ToolCall[] {
    if (!response.includes('```json')) {
      return [];
    }

    try {
      const jsonStart = response.indexOf('```json') + 7;
      const jsonEnd = response.indexOf('```', jsonStart);
      if (jsonEnd === -1) {
        return [];
      }

      const jsonStr = response.substring(jsonStart, jsonEnd).trim();
      const toolData = JSON.parse(jsonStr);

      if (toolData.tool_calls && Array.isArray(toolData.tool_calls)) {
        return toolData.tool_calls;
      } else if (toolData.tool) {
        return [toolData];
      }

      return [];
    } catch (error) {
      console.warn(`无法解析JSON代码块: ${error}`);
      return [];
    }
  }

  // 解析直接的JSON
  private parseDirectJson(response: string): ToolCall[] {
    try {
      const jsonStart = response.indexOf('{');
      if (jsonStart === -1) {
        return [];
      }

      let braceCount = 0;
      for (let i = jsonStart; i < response.length; i++) {
        if (response[i] === '{') {
          braceCount++;
        } else if (response[i] === '}') {
          braceCount--;
          if (braceCount === 0) {
            const jsonStr = response.substring(jsonStart, i + 1);
            const toolData = JSON.parse(jsonStr);

            if (toolData.tool_calls && Array.isArray(toolData.tool_calls)) {
              return toolData.tool_calls;
            } else if (toolData.tool) {
              return [toolData];
            }
            break;
          }
        }
      }
    } catch (error) {
      // 静默处理
    }

    return [];
  }

  // 解析工具提及（后备方案）
  private parseToolMentions(response: string): ToolCall[] {
    const toolCalls: ToolCall[] = [];
    const responseLower = response.toLowerCase();

    // 检查计算相关的关键词
    if (['计算', '算', '加', '减', '乘', '除', '+', '-', '*', '/', '='].some(word => responseLower.includes(word))) {
      const mathPattern = /[\d+\-*/()^\s\.]+/g;
      const matches = response.match(mathPattern);
      if (matches) {
        for (const match of matches.reverse()) {
          if (['+', '-', '*', '/', '^'].some(op => match.includes(op)) && match.length > 1) {
            toolCalls.push({
              tool: 'calculator',
              arguments: { expression: match }
            });
            break;
          }
        }
      }

      // 检查天气相关关键词
      if (['天气', '气温', '温度', '下雨', '晴天'].some(word => responseLower.includes(word))) {
        const cityPattern = /([\u4e00-\u9fa5]{2,4}|[A-Za-z\s]{2,20})(?:的|市)?天气/;
        const matches = response.match(cityPattern);
        if (matches) {
          toolCalls.push({
            tool: 'weather',
            arguments: { city: matches[1].trim() }
          });
        }
      }

      // 检查时间相关关键词
      if (['时间', '几点', '现在', '当前', '日期', '今天'].some(word => responseLower.includes(word))) {
        toolCalls.push({
          tool: 'datetime',
          arguments: { operation: 'current' }
        });
      }
    }

    return toolCalls;
  }

  // 执行工具调用
  private async executeTools(toolCalls: ToolCall[], console?: ConsoleOutput): Promise<ToolResult[]> {
    const results: ToolResult[] = [];

    if (console) {
      console.log('\n🔧 [工具调用阶段] 开始执行工具调用...');
    }

    // 并发执行工具调用
    const maxConcurrent = config.MAX_CONCURRENT_TOOLS;

    for (let i = 0; i < toolCalls.length; i += maxConcurrent) {
      const batch = toolCalls.slice(i, i + maxConcurrent);
      const batchPromises = batch.map(async (toolCall, index) => {
        const globalIndex = i + index;
        const toolName = toolCall.tool;
        const toolArgs = toolCall.arguments;

        if (console) {
          console.log(`  📋 [${globalIndex + 1}] 调用工具: ${toolName}`);
          console.log(`     参数: ${JSON.stringify(toolArgs)}`);
        }

        const tool = this.tools.get(toolName);
        if (tool) {
          try {
            if (console) {
              console.log(`  ⏳ 正在执行 ${toolName}...`);
            }

            const result = await tool.execute(toolArgs);

            if (console) {
              if (result.success) {
                console.log(`  ✅ [${globalIndex + 1}] ${toolName} 执行成功`);
                console.log(`     结果: ${JSON.stringify(result.result)}`);
              } else {
                console.log(`  ❌ [${globalIndex + 1}] ${toolName} 执行失败`);
                console.log(`     错误: ${result.error}`);
              }
              if (result.execution_time) {
                console.log(`     耗时: ${result.execution_time.toFixed(3)}s`);
              }
            }

            return result;
          } catch (error) {
            const errorResult: ToolResult = {
              tool_name: toolName,
              success: false,
              result: null,
              error: `工具执行异常：${error instanceof Error ? error.message : String(error)}`
            };

            if (console) {
              console.log(`  ❌ [${globalIndex + 1}] ${toolName} 执行异常`);
              console.log(`     异常: ${error instanceof Error ? error.message : String(error)}`);
            }

            return errorResult;
          }
        } else {
          const errorResult: ToolResult = {
            tool_name: toolName,
            success: false,
            result: null,
            error: `未知工具：${toolName}`
          };

          if (console) {
            console.log(`  ❌ [${globalIndex + 1}] 未知工具: ${toolName}`);
          }

          return errorResult;
        }
      });

      const batchResults = await Promise.all(batchPromises);
      results.push(...batchResults);
    }

    if (console) {
      console.log(`\n📊 [工具调用总结] 共执行 ${results.length} 个工具调用`);
    }

    return results;
  }

  // 基于工具结果生成最终响应
  private async generateFinalResponse(
    userMessage: string,
    toolCalls: ToolCall[],
    toolResults: ToolResult[]
  ): Promise<string> {
    // 构建工具结果摘要
    const toolSummary = toolCalls.map((call, index) => {
      const result = toolResults[index];
      return `
工具：${call.tool}
参数：${JSON.stringify(call.arguments)}
结果：${result.success ? result.result : result.error}
`;
    }).join('');

    const messages: Message[] = [
      {
        role: MessageRole.SYSTEM,
        content: this.systemPrompt,
        timestamp: new Date()
      },
      {
        role: MessageRole.USER,
        content: userMessage,
        timestamp: new Date()
      },
      {
        role: MessageRole.ASSISTANT,
        content: `我使用了以下工具来回答你的问题：\n${toolSummary}`,
        timestamp: new Date()
      }
    ];

    // 生成最终响应
    const finalPrompt = `
基于以下工具执行结果，请给用户一个清晰、有用的回答：

工具调用：
${toolSummary}

请基于这些结果，直接回答用户的原始问题：${userMessage}
`;

    messages.push({
      role: MessageRole.USER,
      content: finalPrompt,
      timestamp: new Date()
    });

    const finalResponse = await this.llm.chat(messages);

    // 保存到记忆
    await this.memoryManager.addMemory(
      `用户：${userMessage}\n助手：${finalResponse}`,
      MemoryType.SHORT_TERM,
      ['conversation']
    );

    return finalResponse;
  }

  // 获取Agent状态
  async getState(): Promise<{
    messages: Message[];
    current_step: number;
    max_steps: number;
    is_completed: boolean;
    memorySummary: any;
    availableTools: string[];
  }> {
    const memorySummary = await this.memoryManager.compressMemory();

    return {
      messages: this.state.messages,
      current_step: this.state.current_step,
      max_steps: this.state.max_steps,
      is_completed: this.state.is_completed,
      memorySummary,
      availableTools: Array.from(this.tools.keys())
    };
  }

  // 获取记忆摘要
  async getMemorySummary(): Promise<any> {
    return await this.memoryManager.compressMemory();
  }

  // 重置Agent状态
  async reset(): Promise<void> {
    this.state = {
      messages: [],
      memory: [],
      current_step: 0,
      max_steps: config.MAX_STEPS,
      is_completed: false,
      context: {}
    };

    // 保留长期记忆，清理短期记忆
    await this.memoryManager.clearMemory(MemoryType.SHORT_TERM);
    await this.memoryManager.clearMemory(MemoryType.EPISODIC);
  }

  // 添加自定义工具
  async addCustomTool(tool: any): Promise<void> {
    this.tools.set(tool.name, tool);
    console.log(`已添加自定义工具：${tool.name}`);
  }

  // 获取可用工具列表
  getAvailableTools(): string[] {
    return Array.from(this.tools.keys());
  }
}