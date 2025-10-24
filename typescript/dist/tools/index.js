"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.TextProcessingTool = exports.DateTimeTool = exports.WeatherTool = exports.WebSearchTool = exports.CalculatorTool = void 0;
const base_1 = require("../models/base");
class CalculatorTool extends base_1.BaseTool {
    name = 'calculator';
    description = '执行数学计算，支持加减乘除、幂运算、三角函数等';
    parameters = {
        type: 'object',
        properties: {
            expression: {
                type: 'string',
                description: '要计算的数学表达式，例如：2+3*4, sin(0.5), 2^10'
            }
        },
        required: ['expression']
    };
    async execute(args) {
        const startTime = Date.now();
        try {
            const { expression } = args;
            const allowedNames = {
                PI: Math.PI,
                E: Math.E,
                sin: Math.sin,
                cos: Math.cos,
                tan: Math.tan,
                asin: Math.asin,
                acos: Math.acos,
                atan: Math.atan,
                sqrt: Math.sqrt,
                abs: Math.abs,
                round: Math.round,
                min: Math.min,
                max: Math.max,
                sum: (arr) => arr.reduce((a, b) => a + b, 0),
                len: (obj) => obj.length || 0,
                int: Math.floor,
                float: parseFloat
            };
            const processedExpression = expression.replace(/\^/g, '**');
            const safeEval = new Function(...Object.keys(allowedNames), `return ${processedExpression}`);
            const result = safeEval(...Object.values(allowedNames));
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: true,
                result: String(result),
                execution_time: executionTime / 1000
            };
        }
        catch (error) {
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: false,
                result: null,
                error: `计算错误: ${error instanceof Error ? error.message : String(error)}`,
                execution_time: executionTime / 1000
            };
        }
    }
}
exports.CalculatorTool = CalculatorTool;
class WebSearchTool extends base_1.BaseTool {
    name = 'web_search';
    description = '使用搜索引擎在网络上搜索信息';
    parameters = {
        type: 'object',
        properties: {
            query: {
                type: 'string',
                description: '搜索查询关键词'
            },
            num_results: {
                type: 'integer',
                description: '返回结果数量，默认5个',
                default: 5
            }
        },
        required: ['query']
    };
    async execute(args) {
        const startTime = Date.now();
        try {
            const config = (await Promise.resolve().then(() => __importStar(require('@/config')))).default;
            if (!config.SERPER_API_KEY) {
                return {
                    tool_name: this.name,
                    success: false,
                    result: null,
                    error: '未配置SERPER_API_KEY，无法使用搜索功能',
                    execution_time: (Date.now() - startTime) / 1000
                };
            }
            const { query, num_results = 5 } = args;
            const results = Array.from({ length: Math.min(num_results, 5) }, (_, i) => ({
                title: `搜索结果 ${i + 1} - ${query}`,
                link: `https://example.com/result${i + 1}`,
                snippet: `这是关于${query}的搜索结果片段${i + 1}`,
                position: i + 1
            }));
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: true,
                result: results,
                execution_time: executionTime / 1000
            };
        }
        catch (error) {
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: false,
                result: null,
                error: `搜索失败: ${error instanceof Error ? error.message : String(error)}`,
                execution_time: executionTime / 1000
            };
        }
    }
}
exports.WebSearchTool = WebSearchTool;
class WeatherTool extends base_1.BaseTool {
    name = 'weather';
    description = '查询指定城市的天气信息';
    parameters = {
        type: 'object',
        properties: {
            city: {
                type: 'string',
                description: '城市名称，例如：北京、上海、New York'
            }
        },
        required: ['city']
    };
    async execute(args) {
        const startTime = Date.now();
        try {
            const { city } = args;
            const hash = (str) => {
                let h = 0;
                for (let i = 0; i < str.length; i++) {
                    h = ((h << 5) - h) + str.charCodeAt(i);
                    h = h & h;
                }
                return Math.abs(h);
            };
            const weatherData = {
                city,
                temperature: `${15 + (hash(city) % 20)}°C`,
                humidity: `${40 + (hash(city) % 40)}%`,
                weather: ['晴朗', '多云', '小雨'][hash(city) % 3],
                wind: `${5 + (hash(city) % 15)} km/h`,
                update_time: new Date().toLocaleString('zh-CN')
            };
            const weatherReport = `${weatherData.city}天气：${weatherData.weather}，气温${weatherData.temperature}，湿度${weatherData.humidity}，风速${weatherData.wind}。更新时间：${weatherData.update_time}`;
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: true,
                result: weatherReport,
                execution_time: executionTime / 1000
            };
        }
        catch (error) {
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: false,
                result: null,
                error: `天气查询失败: ${error instanceof Error ? error.message : String(error)}`,
                execution_time: executionTime / 1000
            };
        }
    }
}
exports.WeatherTool = WeatherTool;
class DateTimeTool extends base_1.BaseTool {
    name = 'datetime';
    description = '获取当前日期时间，或进行日期时间计算';
    parameters = {
        type: 'object',
        properties: {
            operation: {
                type: 'string',
                enum: ['current', 'format', 'calculate'],
                description: '操作类型：current(当前时间)、format(格式化)、calculate(计算)'
            },
            format: {
                type: 'string',
                description: '日期时间格式，例如：%Y-%m-%d %H:%M:%S'
            },
            calculation: {
                type: 'string',
                description: '计算表达式，例如：+7 days, -2 hours'
            }
        },
        required: ['operation']
    };
    async execute(args) {
        const startTime = Date.now();
        try {
            const { operation, format, calculation } = args;
            const now = new Date();
            let result;
            switch (operation) {
                case 'current':
                    const timeData = {
                        timestamp: now.toISOString(),
                        formatted: now.toLocaleString('zh-CN'),
                        unix_timestamp: Math.floor(now.getTime() / 1000)
                    };
                    result = `当前时间：${timeData.formatted}（时间戳：${timeData.timestamp}，Unix时间戳：${timeData.unix_timestamp}）`;
                    break;
                case 'format':
                    const formatStr = format || '%Y-%m-%d %H:%M:%S';
                    result = now.toLocaleString('zh-CN');
                    break;
                case 'calculate':
                    result = `日期计算功能待实现: ${calculation || ''}`;
                    break;
                default:
                    throw new Error(`不支持的操作: ${operation}`);
            }
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: true,
                result,
                execution_time: executionTime / 1000
            };
        }
        catch (error) {
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: false,
                result: null,
                error: `日期时间操作失败: ${error instanceof Error ? error.message : String(error)}`,
                execution_time: executionTime / 1000
            };
        }
    }
}
exports.DateTimeTool = DateTimeTool;
class TextProcessingTool extends base_1.BaseTool {
    name = 'text_processing';
    description = '文本处理功能：字数统计、格式转换、编码检测等';
    parameters = {
        type: 'object',
        properties: {
            text: {
                type: 'string',
                description: '要处理的文本内容'
            },
            operation: {
                type: 'string',
                enum: ['count', 'upper', 'lower', 'reverse', 'extract_urls'],
                description: '处理操作类型'
            }
        },
        required: ['text', 'operation']
    };
    async execute(args) {
        const startTime = Date.now();
        try {
            const { text, operation } = args;
            let result;
            switch (operation) {
                case 'count':
                    const textStats = {
                        characters: text.length,
                        words: text.split(/\s+/).filter(word => word.length > 0).length,
                        lines: text.split('\n').length,
                        spaces: (text.match(/\s/g) || []).length
                    };
                    result = `文本统计：字符数 ${textStats.characters}，单词数 ${textStats.words}，行数 ${textStats.lines}，空格数 ${textStats.spaces}`;
                    break;
                case 'upper':
                    result = text.toUpperCase();
                    break;
                case 'lower':
                    result = text.toLowerCase();
                    break;
                case 'reverse':
                    result = text.split('').reverse().join('');
                    break;
                case 'extract_urls':
                    const urlPattern = /https?:\/\/(?:[-\w.])+(?:[:\d]+)?(?:\/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?)?/g;
                    result = text.match(urlPattern) || [];
                    break;
                default:
                    throw new Error(`不支持的操作: ${operation}`);
            }
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: true,
                result,
                execution_time: executionTime / 1000
            };
        }
        catch (error) {
            const executionTime = Date.now() - startTime;
            return {
                tool_name: this.name,
                success: false,
                result: null,
                error: `文本处理失败: ${error instanceof Error ? error.message : String(error)}`,
                execution_time: executionTime / 1000
            };
        }
    }
}
exports.TextProcessingTool = TextProcessingTool;
//# sourceMappingURL=index.js.map