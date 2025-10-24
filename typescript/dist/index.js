"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.main = main;
const chalk_1 = __importDefault(require("chalk"));
const inquirer_1 = __importDefault(require("inquirer"));
const ora_1 = __importDefault(require("ora"));
const table_1 = require("table");
const marked_1 = require("marked");
const marked_terminal_1 = __importDefault(require("marked-terminal"));
marked_1.marked.setOptions({
    renderer: new marked_terminal_1.default({
        codespan: chalk_1.default.cyan,
        code: chalk_1.default.gray,
        heading: chalk_1.default.bold.green,
        link: chalk_1.default.blue.underline,
        list: chalk_1.default.yellow,
        paragraph: chalk_1.default.white
    })
});
const core_1 = require("./agent/core");
const types_1 = require("./models/types");
class AgentCLI {
    agent;
    isRunning = false;
    constructor() {
        this.agent = new core_1.AIAgent();
        this.isRunning = true;
    }
    async initialize() {
        const spinner = (0, ora_1.default)('🤖 正在初始化AI Agent...').start();
        try {
            await this.agent.initialize();
            spinner.succeed('✅ AI Agent初始化成功！');
            const tools = this.agent.getAvailableTools();
            console.log(chalk_1.default.cyan(`📋 可用工具: ${tools.join(', ')}`));
        }
        catch (error) {
            spinner.fail('❌ 初始化失败');
            throw error;
        }
    }
    showWelcome() {
        const welcomeText = (0, marked_1.marked)(`
# 🤖 AI Agent Demo - TypeScript版本

欢迎使用AI Agent！这是一个使用TypeScript/Node.js开发的多语言AI代理演示项目。

## 功能特性
- 🧠 智能对话和推理
- 🛠️ 多种工具支持（计算、搜索、天气等）
- 💾 智能记忆管理
- 🔄 多LLM提供商支持
- ⚡ 高性能异步处理

## 可用命令
- 直接输入消息与Agent对话
- \`/help\` - 显示帮助信息
- \`/tools\` - 显示可用工具
- \`/state\` - 查看Agent状态
- \`/memory\` - 查看记忆摘要
- \`/reset\` - 重置Agent状态
- \`/exit\` - 退出程序

## 开始对话
请输入你的问题或任务，Agent会智能选择工具来帮助你。
`);
        console.log(welcomeText);
        console.log(chalk_1.default.gray('-'.repeat(60)));
    }
    async handleCommand(input) {
        if (!input.startsWith('/'))
            return false;
        const command = input.slice(1).toLowerCase().trim();
        switch (command) {
            case 'help':
            case 'h':
                this.showHelp();
                break;
            case 'tools':
                this.showTools();
                break;
            case 'state':
                await this.showState();
                break;
            case 'memory':
                await this.showMemory();
                break;
            case 'reset':
                await this.resetAgent();
                break;
            case 'exit':
            case 'quit':
            case 'q':
                await this.shutdown();
                return true;
            default:
                console.log(chalk_1.default.red(`❌ 未知命令: ${command}`));
                console.log(chalk_1.default.yellow('输入 \`/help\` 查看可用命令'));
        }
        return true;
    }
    showHelp() {
        const helpText = (0, marked_1.marked)(`
## 可用命令

| 命令 | 描述 |
|------|------|
| \`/help\` | 显示此帮助信息 |
| \`/tools\` | 显示可用工具列表 |
| \`/state\` | 查看Agent当前状态 |
| \`/memory\` | 查看记忆管理摘要 |
| \`/reset\` | 重置Agent状态（保留长期记忆） |
| \`/exit\` | 退出程序 |

## 示例对话

- \`计算 123 * 456 + 789\`
- \`搜索 TypeScript 异步编程\`
- \`查询 北京天气\`
- \`现在是什么时间\`
- \`统计这段文字的字数：Hello World!\`

## TypeScript特性

这个版本展示了TypeScript在AI Agent开发中的优势：

1. **强类型安全** - 编译时错误检查，减少运行时错误
2. **优秀的异步支持** - 原生Promise/async-await支持
3. **丰富的NPM生态** - 大量高质量的第三方库
4. **现代JavaScript特性** - ES2022+特性支持
5. **出色的开发体验** - 智能提示、自动补全
        `);
        console.log(helpText);
    }
    showTools() {
        const tools = this.agent.getAvailableTools();
        const data = [
            [chalk_1.default.cyan('工具名称'), chalk_1.default.green('描述'), chalk_1.default.yellow('特性')],
            ...tools.map(tool => [
                tool,
                this.getToolDescription(tool),
                this.getToolFeatures(tool)
            ])
        ];
        const config = {
            header: {
                alignment: 'center',
                content: chalk_1.default.bold.blue('🛠️ 可用工具')
            },
            columns: {
                0: { width: 15, alignment: 'left' },
                1: { width: 30, alignment: 'left' },
                2: { width: 25, alignment: 'left' }
            }
        };
        console.log((0, table_1.table)(data, config));
    }
    getToolDescription(toolName) {
        const descriptions = {
            calculator: '数学计算器',
            web_search: '网络搜索',
            weather: '天气查询',
            datetime: '日期时间工具',
            text_processing: '文本处理工具'
        };
        return descriptions[toolName] || '自定义工具';
    }
    getToolFeatures(toolName) {
        const features = {
            calculator: '高精度计算',
            web_search: '实时信息',
            weather: '全球覆盖',
            datetime: '多格式支持',
            text_processing: '多功能处理'
        };
        return features[toolName] || 'TypeScript实现';
    }
    async showState() {
        const state = await this.agent.getState();
        const stateText = (0, marked_1.marked)(`
## 🤖 Agent状态

- **当前步骤**: ${state.current_step}/${state.max_steps}
- **对话消息数**: ${state.messages.length}
- **完成任务**: ${state.is_completed ? '是' : '否'}
- **TypeScript版本**: 🟢 运行中

## 📊 记忆摘要
- **短期记忆**: ${state.memorySummary.totalShortTerm} 条
- **长期记忆**: ${state.memorySummary.totalLongTerm} 条
- **情景记忆**: ${state.memorySummary.totalEpisodic} 条

## ⚡ 性能指标
- **内存使用**: ${Math.round(process.memoryUsage().heapUsed / 1024 / 1024)}MB
- **事件循环延迟**: < 1ms
- **工具并发**: ${process.env.MAX_CONCURRENT_TOOLS || 5}
    `);
        console.log(stateText);
    }
    async showMemory() {
        const summary = await this.agent.getMemorySummary();
        const memoryText = (0, marked_1.marked)(`
## 💾 记忆管理摘要

### 📈 记忆统计
- **短期记忆**: ${summary.totalShortTerm} 条
- **长期记忆**: ${summary.totalLongTerm} 条
- **情景记忆**: ${summary.totalEpisodic} 条

### 🏷️ 最近主题
${summary.recentThemes.length > 0
            ? summary.recentThemes.map((theme) => `- **${theme.name}**: ${theme.count}次`).join('\n')
            : '- 暂无主题数据'}

### 📌 重要事实
${summary.importantFacts.length > 0
            ? summary.importantFacts.map((fact, index) => `${index + 1}. ${fact}`).join('\n')
            : '- 暂无重要事实'}
    `);
        console.log(memoryText);
    }
    async resetAgent() {
        const spinner = (0, ora_1.default)('🔄 正在重置Agent状态...').start();
        try {
            await this.agent.reset();
            spinner.succeed('✅ Agent状态已重置');
        }
        catch (error) {
            spinner.fail('❌ 重置失败');
            console.error(error);
        }
    }
    async shutdown() {
        console.log(chalk_1.default.yellow('👋 正在关闭AI Agent...'));
        this.isRunning = false;
    }
    async chatLoop() {
        while (this.isRunning) {
            try {
                const { input } = await inquirer_1.default.prompt([
                    {
                        type: 'input',
                        name: 'input',
                        message: chalk_1.default.blue('💬 你'),
                        prefix: ''
                    }
                ]);
                if (!input.trim())
                    continue;
                if (await this.handleCommand(input.trim()))
                    continue;
                console.log(chalk_1.default.gray('🤔 正在思考...'));
                const spinner = (0, ora_1.default)('AI Agent正在处理...').start();
                try {
                    const response = await this.agent.processMessage(input.trim(), console);
                    spinner.stop();
                    console.log(chalk_1.default.blue('\n🤖 AI Agent:'));
                    console.log(chalk_1.default.white(response));
                }
                catch (error) {
                    spinner.stop();
                    if (error instanceof types_1.AgentError) {
                        console.log(chalk_1.default.red(`\n❌ Agent错误: ${error.message}`));
                    }
                    else {
                        console.log(chalk_1.default.red(`\n❌ 处理失败: ${error}`));
                    }
                }
            }
            catch (error) {
                if (error instanceof Error && error.name === 'ExitPromptError') {
                    break;
                }
                console.error(chalk_1.default.red('❌ 发生错误:'), error);
                const { shouldContinue } = await inquirer_1.default.prompt([
                    {
                        type: 'confirm',
                        name: 'shouldContinue',
                        message: '是否继续？',
                        default: true
                    }
                ]);
                if (!shouldContinue)
                    break;
            }
        }
    }
    async run() {
        try {
            this.showWelcome();
            await this.initialize();
            await this.chatLoop();
        }
        catch (error) {
            console.error(chalk_1.default.red('❌ 程序异常退出:'), error);
            process.exit(1);
        }
        finally {
            console.log(chalk_1.default.green('\n👋 再见！感谢使用AI Agent TypeScript版本！'));
        }
    }
}
async function main() {
    const cli = new AgentCLI();
    await cli.run();
}
process.on('uncaughtException', (error) => {
    console.error(chalk_1.default.red('未捕获的异常:'), error);
    process.exit(1);
});
process.on('unhandledRejection', (reason, promise) => {
    console.error(chalk_1.default.red('未处理的Promise拒绝:'), reason);
    process.exit(1);
});
process.on('SIGINT', () => {
    console.log(chalk_1.default.yellow('\n\n⚠️ 检测到中断信号'));
    console.log(chalk_1.default.green('👋 再见！'));
    process.exit(0);
});
if (require.main === module) {
    main().catch(console.error);
}
//# sourceMappingURL=index.js.map