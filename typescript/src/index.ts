/**
 * AI Agent Demo - TypeScript/Node.js版本
 * 主程序入口
 */
import chalk from 'chalk';
import inquirer from 'inquirer';
import ora from 'ora';
import { table } from 'table';
import { marked } from 'marked';
import TerminalRenderer from 'marked-terminal';

// 配置marked终端渲染器
marked.setOptions({
  renderer: new TerminalRenderer({
    codespan: chalk.cyan,
    code: chalk.gray,
    heading: chalk.bold.green,
    link: chalk.blue.underline,
    list: chalk.yellow,
    paragraph: chalk.white
  })
});

import { AIAgent } from './agent/core';
import { AgentError } from './models/types';

class AgentCLI {
  private agent: AIAgent;
  private isRunning: boolean = false;

  constructor() {
    this.agent = new AIAgent();
    this.isRunning = true;
  }

  private async initialize(): Promise<void> {
    const spinner = ora('🤖 正在初始化AI Agent...').start();

    try {
      await this.agent.initialize();
      spinner.succeed('✅ AI Agent初始化成功！');

      const tools = this.agent.getAvailableTools();
      console.log(chalk.cyan(`📋 可用工具: ${tools.join(', ')}`));

    } catch (error) {
      spinner.fail('❌ 初始化失败');
      throw error;
    }
  }

  private showWelcome(): void {
    const welcomeText = marked(`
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
    console.log(chalk.gray('-'.repeat(60)));
  }

  private async handleCommand(input: string): Promise<boolean> {
    if (!input.startsWith('/')) return false;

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
        console.log(chalk.red(`❌ 未知命令: ${command}`));
        console.log(chalk.yellow('输入 \`/help\` 查看可用命令'));
    }

    return true;
  }

  private showHelp(): void {
    const helpText = marked(`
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

  private showTools(): void {
    const tools = this.agent.getAvailableTools();

    const data = [
      [chalk.cyan('工具名称'), chalk.green('描述'), chalk.yellow('特性')],
      ...tools.map(tool => [
        tool,
        this.getToolDescription(tool),
        this.getToolFeatures(tool)
      ])
    ];

    const config = {
      header: {
        alignment: 'center' as const,
        content: chalk.bold.blue('🛠️ 可用工具')
      },
      columns: {
        0: { width: 15, alignment: 'left' as const },
        1: { width: 30, alignment: 'left' as const },
        2: { width: 25, alignment: 'left' as const }
      }
    };

    console.log(table(data, config));
  }

  private getToolDescription(toolName: string): string {
    const descriptions: Record<string, string> = {
      calculator: '数学计算器',
      web_search: '网络搜索',
      weather: '天气查询',
      datetime: '日期时间工具',
      text_processing: '文本处理工具'
    };
    return descriptions[toolName] || '自定义工具';
  }

  private getToolFeatures(toolName: string): string {
    const features: Record<string, string> = {
      calculator: '高精度计算',
      web_search: '实时信息',
      weather: '全球覆盖',
      datetime: '多格式支持',
      text_processing: '多功能处理'
    };
    return features[toolName] || 'TypeScript实现';
  }

  private async showState(): Promise<void> {
    const state = await this.agent.getState();

    const stateText = marked(`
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

  private async showMemory(): Promise<void> {
    const summary = await this.agent.getMemorySummary();

    const memoryText = marked(`
## 💾 记忆管理摘要

### 📈 记忆统计
- **短期记忆**: ${summary.totalShortTerm} 条
- **长期记忆**: ${summary.totalLongTerm} 条
- **情景记忆**: ${summary.totalEpisodic} 条

### 🏷️ 最近主题
${summary.recentThemes.length > 0
  ? summary.recentThemes.map((theme: any) => `- **${theme.name}**: ${theme.count}次`).join('\n')
  : '- 暂无主题数据'
}

### 📌 重要事实
${summary.importantFacts.length > 0
  ? summary.importantFacts.map((fact: string, index: number) => `${index + 1}. ${fact}`).join('\n')
  : '- 暂无重要事实'
}
    `);

    console.log(memoryText);
  }

  private async resetAgent(): Promise<void> {
    const spinner = ora('🔄 正在重置Agent状态...').start();

    try {
      await this.agent.reset();
      spinner.succeed('✅ Agent状态已重置');
    } catch (error) {
      spinner.fail('❌ 重置失败');
      console.error(error);
    }
  }

  private async shutdown(): Promise<void> {
    console.log(chalk.yellow('👋 正在关闭AI Agent...'));
    this.isRunning = false;
  }

  private async chatLoop(): Promise<void> {
    while (this.isRunning) {
      try {
        const { input } = await inquirer.prompt([
          {
            type: 'input',
            name: 'input',
            message: chalk.blue('💬 你'),
            prefix: ''
          }
        ]);

        if (!input.trim()) continue;

        // 检查是否为命令
        if (await this.handleCommand(input.trim())) continue;

        // 处理普通消息
        console.log(chalk.gray('🤔 正在思考...'));

        const spinner = ora('AI Agent正在处理...').start();

        try {
          const response = await this.agent.processMessage(input.trim(), console);
          spinner.stop();

          console.log(chalk.blue('\n🤖 AI Agent:'));
          console.log(chalk.white(response));

        } catch (error) {
          spinner.stop();

          if (error instanceof AgentError) {
            console.log(chalk.red(`\n❌ Agent错误: ${error.message}`));
          } else {
            console.log(chalk.red(`\n❌ 处理失败: ${error}`));
          }
        }

      } catch (error) {
        if (error instanceof Error && error.name === 'ExitPromptError') {
          break;
        }
        console.error(chalk.red('❌ 发生错误:'), error);

        const { shouldContinue } = await inquirer.prompt([
          {
            type: 'confirm',
            name: 'shouldContinue',
            message: '是否继续？',
            default: true
          }
        ]);

        if (!shouldContinue) break;
      }
    }
  }

  public async run(): Promise<void> {
    try {
      // 显示欢迎信息
      this.showWelcome();

      // 初始化Agent
      await this.initialize();

      // 开始对话循环
      await this.chatLoop();

    } catch (error) {
      console.error(chalk.red('❌ 程序异常退出:'), error);
      process.exit(1);
    } finally {
      console.log(chalk.green('\n👋 再见！感谢使用AI Agent TypeScript版本！'));
    }
  }
}

// 主函数
async function main() {
  const cli = new AgentCLI();
  await cli.run();
}

// 处理未捕获的异常
process.on('uncaughtException', (error) => {
  console.error(chalk.red('未捕获的异常:'), error);
  process.exit(1);
});

process.on('unhandledRejection', (reason, promise) => {
  console.error(chalk.red('未处理的Promise拒绝:'), reason);
  process.exit(1);
});

// 处理中断信号
process.on('SIGINT', () => {
  console.log(chalk.yellow('\n\n⚠️ 检测到中断信号'));
  console.log(chalk.green('👋 再见！'));
  process.exit(0);
});

// 启动应用
if (require.main === module) {
  main().catch(console.error);
}

export { main };