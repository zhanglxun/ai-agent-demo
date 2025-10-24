"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.AIAgent = void 0;
const types_1 = require("../models/types");
const providers_1 = require("../llm/providers");
const memory_1 = require("../memory");
const tools_1 = require("../tools");
const config_1 = __importDefault(require("../config"));
class AIAgent {
    llm;
    memoryManager;
    tools = new Map();
    state;
    systemPrompt;
    constructor(llmProvider, model) {
        this.llm = providers_1.LLMFactory.createLLM(llmProvider, model);
        this.memoryManager = new memory_1.MemoryManager(config_1.default.MEMORY_SIZE);
        this.initializeTools();
        this.state = {
            messages: [],
            memory: [],
            current_step: 0,
            max_steps: config_1.default.MAX_STEPS,
            is_completed: false,
            context: {}
        };
        this.systemPrompt = this.getSystemPrompt();
    }
    initializeTools() {
        this.tools.set('calculator', new tools_1.CalculatorTool());
        this.tools.set('web_search', new tools_1.WebSearchTool());
        this.tools.set('weather', new tools_1.WeatherTool());
        this.tools.set('datetime', new tools_1.DateTimeTool());
        this.tools.set('text_processing', new tools_1.TextProcessingTool());
    }
    getSystemPrompt() {
        return `
你是一个智能AI助手，可以帮助用户完成各种任务。

你的能力包括：
- 使用计算器进行数学计算
- 搜索网络信息
- 查询天气信息
- 处理日期时间
- 文本处理和分析

当前配置：
- 最大执行步骤：${config_1.default.MAX_STEPS}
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
    async initialize() {
        console.log(`🧠 LLM提供商: ${config_1.default.DEFAULT_LLM}`);
        console.log(`📝 记忆容量: ${config_1.default.MEMORY_SIZE}`);
    }
    async processMessage(userMessage, console) {
        try {
            if (console) {
                console.log(`\n🧠 [推理阶段] AI Agent正在分析用户需求...`);
            }
            const userMsg = {
                role: types_1.MessageRole.USER,
                content: userMessage,
                timestamp: new Date()
            };
            this.state.messages.push(userMsg);
            const context = await this.memoryManager.getContextWindow();
            const messages = [
                {
                    role: types_1.MessageRole.SYSTEM,
                    content: this.systemPrompt,
                    timestamp: new Date()
                },
                {
                    role: types_1.MessageRole.USER,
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
            const response = await this.llm.chat(messages);
            if (console) {
                console.log(`  🤖 LLM思考过程: ${response.substring(0, 150)}...`);
            }
            const toolCalls = this.parseToolCalls(response);
            if (toolCalls.length > 0) {
                if (console) {
                    console.log(`  🎯 识别到 ${toolCalls.length} 个工具调用需求`);
                }
                const toolResults = await this.executeTools(toolCalls, console);
                if (console) {
                    console.log('📝 [生成回答] 基于工具执行结果生成最终回答...');
                }
                const finalResponse = await this.generateFinalResponse(userMessage, toolCalls, toolResults);
                const assistantMsg = {
                    role: types_1.MessageRole.ASSISTANT,
                    content: finalResponse,
                    timestamp: new Date()
                };
                this.state.messages.push(assistantMsg);
                return finalResponse;
            }
            else {
                if (console) {
                    console.log('  💬 直接回答，无需使用工具');
                }
                const assistantMsg = {
                    role: types_1.MessageRole.ASSISTANT,
                    content: response,
                    timestamp: new Date()
                };
                this.state.messages.push(assistantMsg);
                return response;
            }
        }
        catch (error) {
            const errorMsg = `处理消息时发生错误：${error instanceof Error ? error.message : String(error)}`;
            if (console && console.error) {
                console.error(`❌ 处理失败: ${errorMsg}`);
            }
            return errorMsg;
        }
    }
    parseToolCalls(response) {
        const toolCalls = [];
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
            }
            catch (error) {
                console.debug(`解析方法失败: ${error}`);
                continue;
            }
        }
        return toolCalls;
    }
    parseJsonCodeBlock(response) {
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
            }
            else if (toolData.tool) {
                return [toolData];
            }
            return [];
        }
        catch (error) {
            console.warn(`无法解析JSON代码块: ${error}`);
            return [];
        }
    }
    parseDirectJson(response) {
        try {
            const jsonStart = response.indexOf('{');
            if (jsonStart === -1) {
                return [];
            }
            let braceCount = 0;
            for (let i = jsonStart; i < response.length; i++) {
                if (response[i] === '{') {
                    braceCount++;
                }
                else if (response[i] === '}') {
                    braceCount--;
                    if (braceCount === 0) {
                        const jsonStr = response.substring(jsonStart, i + 1);
                        const toolData = JSON.parse(jsonStr);
                        if (toolData.tool_calls && Array.isArray(toolData.tool_calls)) {
                            return toolData.tool_calls;
                        }
                        else if (toolData.tool) {
                            return [toolData];
                        }
                        break;
                    }
                }
            }
        }
        catch (error) {
        }
        return [];
    }
    parseToolMentions(response) {
        const toolCalls = [];
        const responseLower = response.toLowerCase();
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
            if (['时间', '几点', '现在', '当前', '日期', '今天'].some(word => responseLower.includes(word))) {
                toolCalls.push({
                    tool: 'datetime',
                    arguments: { operation: 'current' }
                });
            }
        }
        return toolCalls;
    }
    async executeTools(toolCalls, console) {
        const results = [];
        if (console) {
            console.log('\n🔧 [工具调用阶段] 开始执行工具调用...');
        }
        const maxConcurrent = config_1.default.MAX_CONCURRENT_TOOLS;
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
                            }
                            else {
                                console.log(`  ❌ [${globalIndex + 1}] ${toolName} 执行失败`);
                                console.log(`     错误: ${result.error}`);
                            }
                            if (result.execution_time) {
                                console.log(`     耗时: ${result.execution_time.toFixed(3)}s`);
                            }
                        }
                        return result;
                    }
                    catch (error) {
                        const errorResult = {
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
                }
                else {
                    const errorResult = {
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
    async generateFinalResponse(userMessage, toolCalls, toolResults) {
        const toolSummary = toolCalls.map((call, index) => {
            const result = toolResults[index];
            return `
工具：${call.tool}
参数：${JSON.stringify(call.arguments)}
结果：${result.success ? result.result : result.error}
`;
        }).join('');
        const messages = [
            {
                role: types_1.MessageRole.SYSTEM,
                content: this.systemPrompt,
                timestamp: new Date()
            },
            {
                role: types_1.MessageRole.USER,
                content: userMessage,
                timestamp: new Date()
            },
            {
                role: types_1.MessageRole.ASSISTANT,
                content: `我使用了以下工具来回答你的问题：\n${toolSummary}`,
                timestamp: new Date()
            }
        ];
        const finalPrompt = `
基于以下工具执行结果，请给用户一个清晰、有用的回答：

工具调用：
${toolSummary}

请基于这些结果，直接回答用户的原始问题：${userMessage}
`;
        messages.push({
            role: types_1.MessageRole.USER,
            content: finalPrompt,
            timestamp: new Date()
        });
        const finalResponse = await this.llm.chat(messages);
        await this.memoryManager.addMemory(`用户：${userMessage}\n助手：${finalResponse}`, types_1.MemoryType.SHORT_TERM, ['conversation']);
        return finalResponse;
    }
    async getState() {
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
    async getMemorySummary() {
        return await this.memoryManager.compressMemory();
    }
    async reset() {
        this.state = {
            messages: [],
            memory: [],
            current_step: 0,
            max_steps: config_1.default.MAX_STEPS,
            is_completed: false,
            context: {}
        };
        await this.memoryManager.clearMemory(types_1.MemoryType.SHORT_TERM);
        await this.memoryManager.clearMemory(types_1.MemoryType.EPISODIC);
    }
    async addCustomTool(tool) {
        this.tools.set(tool.name, tool);
        console.log(`已添加自定义工具：${tool.name}`);
    }
    getAvailableTools() {
        return Array.from(this.tools.keys());
    }
}
exports.AIAgent = AIAgent;
//# sourceMappingURL=core.js.map