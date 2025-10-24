#!/usr/bin/env python3
"""
LangChain AI Agent Demo - 主入口文件
一个基于LangChain框架的模块化AI Agent实现，用于学习LangChain的核心概念和最佳实践

这个项目展示了如何使用LangChain构建一个完整的AI Agent系统，包括：
- 模块化的工具系统
- 可扩展的Agent架构
- 灵活的记忆管理
- 多LLM提供商支持
- 详细的日志和监控

运行方式：
python main.py
"""

import os
import sys
from pathlib import Path
from typing import Optional

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入必要的模块
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.markdown import Markdown

# 导入项目模块
from src.config.settings import AgentConfig, get_config
from src.agents import create_agent
from src.tools import create_tools_from_config
from src.utils.logger import setup_logging, get_logger

# 初始化Rich控制台
console = Console()

# 创建主日志器
logger = get_logger(__name__)


class LangChainAgentDemo:
    """LangChain Agent Demo主类"""

    def __init__(self):
        """初始化Demo"""
        self.config: Optional[AgentConfig] = None
        self.agent = None
        self.is_running = False

        # 初始化配置
        self._initialize_config()

    def _initialize_config(self):
        """初始化配置"""
        try:
            console.print("🔧 正在加载配置...", style="blue")
            self.config = get_config()
            console.print(f"✅ 配置加载成功！Agent: {self.config.agent_name}", style="green")
        except Exception as e:
            console.print(f"❌ 配置加载失败: {e}", style="red")
            self._show_configuration_help()
            sys.exit(1)

    def _show_configuration_help(self):
        """显示配置帮助信息"""
        help_text = """
# 🔧 配置帮助

## 1. 环境变量配置

请创建 `.env` 文件并配置以下变量：

### OpenAI配置（推荐）
```bash
OPENAI_API_KEY=your_openai_api_key_here
DEFAULT_LLM=openai
```

### Anthropic配置
```bash
ANTHROPIC_API_KEY=your_anthropic_api_key_here
DEFAULT_LLM=anthropic
```

## 2. 可选配置

```bash
# Agent配置
AGENT_NAME=MyAgent
AGENT_DESCRIPTION=一个智能助手
AGENT_TYPE=zero_shot

# 记忆配置
MEMORY_TYPE=buffer
MEMORY_SIZE=2000

# 工具配置
ENABLED_TOOLS=calculator,datetime,text_processor,web_search

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/agent.log
```

## 3. 安装依赖

```bash
pip install -r requirements.txt
```

## 4. 获取API密钥

- **OpenAI**: https://platform.openai.com/api-keys
- **Anthropic**: https://console.anthropic.com/

配置完成后重新运行程序。
        """
        console.print(Markdown(help_text))

    def display_welcome_screen(self):
        """显示欢迎界面"""
        welcome_text = f"""
# 🤖 LangChain AI Agent Demo

## 📋 项目信息

- **Agent名称**: {self.config.agent_name}
- **Agent类型**: {self.config.agent_type}
- **LLM提供商**: {self.config.llm.default_provider}
- **记忆类型**: {self.config.memory.memory_type}
- **启用工具**: {', '.join(self.config.get_enabled_tools())}

## 🎯 功能特性

### 🛠️ 丰富的工具集
- **计算器**: 数学计算和表达式求解
- **日期时间**: 时间查询和日期计算
- **文本处理**: 文本分析和格式化
- **网络搜索**: 实时信息检索
- **天气查询**: 全球天气信息

### 🧠 智能Agent架构
- **Zero Shot Agent**: 基于描述的简单推理
- **ReAct Agent**: 推理-行动-观察循环
- **记忆系统**: 对话历史和长期记忆
- **错误处理**: 智能错误恢复机制

### 📊 完善的监控
- **详细日志**: 分级日志记录
- **性能统计**: 执行时间和成功率
- **状态监控**: 实时Agent状态
- **调试支持**: 详细的执行过程

## 🚀 开始使用

输入 `/help` 查看可用命令
输入 `/examples` 查看使用示例
直接输入问题开始对话
输入 `/exit` 退出程序

---
**基于LangChain框架构建 | Version 2.0.0**
        """
        console.print(Markdown(welcome_text))

    def display_help(self):
        """显示帮助信息"""
        help_table = Table(title="📚 可用命令", show_header=True, header_style="bold magenta")
        help_table.add_column("命令", style="cyan", width=20)
        help_table.add_column("描述", style="white", width=50)
        help_table.add_column("示例", style="green", width=30)

        commands = [
            ("/help", "显示帮助信息", "/help"),
            ("/examples", "显示使用示例", "/examples"),
            ("/status", "查看Agent状态", "/status"),
            ("/tools", "查看可用工具", "/tools"),
            ("/memory", "查看记忆内容", "/memory"),
            ("/config", "查看当前配置", "/config"),
            ("/stats", "查看性能统计", "/stats"),
            ("/clear", "清空对话记忆", "/clear"),
            ("/reset", "重置Agent", "/reset"),
            ("/exit", "退出程序", "/exit"),
        ]

        for command, description, example in commands:
            help_table.add_row(command, description, example)

        console.print(help_table)

    def display_examples(self):
        """显示使用示例"""
        examples_table = Table(title="💡 使用示例", show_header=True, header_style="bold blue")
        examples_table.add_column("类别", style="cyan", width=15)
        examples_table.add_column("示例", style="white", width=60)
        examples_table.add_column("说明", style="green", width=25)

        examples = [
            ("数学计算", "计算 123 * 456 + 789", "使用计算器工具进行数学运算"),
            ("时间查询", "现在几点了？明天是星期几？", "获取当前时间和日期信息"),
            ("文本处理", "分析这段文字的情感：今天天气真好！", "使用文本处理工具分析内容"),
            ("网络搜索", "搜索 Python LangChain 最新教程", "使用搜索工具获取实时信息"),
            ("天气查询", "查询北京今天的天气情况", "获取指定城市的天气信息"),
            ("复杂任务", "帮我计算项目预算，然后搜索相关市场信息", "多工具协作完成复杂任务"),
            ("简单对话", "你好，请介绍一下自己", "无需工具的直接对话"),
        ]

        for category, example, description in examples:
            examples_table.add_row(category, example, description)

        console.print(examples_table)

    def initialize_agent(self):
        """初始化Agent"""
        try:
            console.print("🚀 正在初始化Agent...", style="blue")

            # 创建工具列表
            tools = create_tools_from_config(self.config)
            console.print(f"🛠️ 工具加载完成: {len(tools)} 个工具", style="green")

            # 创建Agent
            self.agent = create_agent(
                agent_type=self.config.agent_type,
                config=self.config,
                tools=tools
            )

            console.print(f"✅ Agent初始化成功！类型: {self.config.agent_type}", style="green")

            # 显示Agent信息
            self.display_agent_info()

        except Exception as e:
            console.print(f"❌ Agent初始化失败: {e}", style="red")
            logger.error(f"Agent初始化失败: {e}")
            raise

    def display_agent_info(self):
        """显示Agent信息"""
        if not self.agent:
            return

        info = self.agent.get_agent_info()

        # 创建信息表格
        info_table = Table(title="🤖 Agent信息", show_header=False)
        info_table.add_column("属性", style="cyan", width=20)
        info_table.add_column("值", style="white", width=50)

        info_items = [
            ("名称", info['name']),
            ("类型", info['type']),
            ("描述", info['description']),
            ("工具数量", str(info['tools_count'])),
            ("记忆类型", info['memory_type']),
            ("最大迭代", str(info['max_iterations'])),
            ("详细模式", "开启" if info['verbose'] else "关闭"),
            ("LLM提供商", info['llm_provider']),
        ]

        for key, value in info_items:
            info_table.add_row(key, value)

        console.print(info_table)

        # 显示工具列表
        tools_info = self.agent.get_tools_info()
        if tools_info:
            tools_table = Table(title="🛠️ 可用工具", show_header=True, header_style="bold blue")
            tools_table.add_column("工具名", style="cyan", width=20)
            tools_table.add_column("描述", style="white", width=60)

            for tool in tools_info:
                tools_table.add_row(tool['name'], tool['description'])

            console.print(tools_table)

    def display_status(self):
        """显示Agent状态"""
        if not self.agent:
            console.print("❌ Agent未初始化", style="red")
            return

        state = self.agent.get_state()
        stats = self.agent.get_performance_stats()

        # 状态表格
        status_table = Table(title="📊 Agent状态", show_header=False)
        status_table.add_column("指标", style="cyan", width=25)
        status_table.add_column("值", style="white", width=35)

        status_items = [
            ("Agent名称", state['agent_name']),
            ("Agent类型", state['agent_type']),
            ("当前状态", "运行中" if state['execution_state']['is_running'] else "空闲"),
            ("总执行次数", str(stats['total_executions'])),
            ("成功执行", str(stats['successful_executions'])),
            ("失败执行", str(stats['failed_executions'])),
            ("成功率", f"{stats['success_rate']:.1%}"),
            ("平均执行时间", f"{stats['average_execution_time']:.2f}秒"),
            ("工具数量", str(state['tools_count'])),
            ("记忆类型", state['memory_type']),
        ]

        for key, value in status_items:
            status_table.add_row(key, value)

        console.print(status_table)

        # 显示最近的执行状态
        execution_state = state['execution_state']
        if execution_state['last_result']:
            console.print(Panel(
                f"最后执行结果:\n{execution_state['last_result'][:200]}...",
                title="📝 最近执行",
                border_style="blue"
            ))

    def display_memory_content(self):
        """显示记忆内容"""
        if not self.agent:
            console.print("❌ Agent未初始化", style="red")
            return

        memory_content = self.agent.get_memory_content()

        if memory_content['memory_type'] is None:
            console.print("📝 记忆系统未启用", style="yellow")
            return

        memory_table = Table(title="🧠 记忆内容", show_header=False)
        memory_table.add_column("属性", style="cyan", width=20)
        memory_table.add_column("值", style="white", width=60)

        memory_items = [
            ("记忆类型", memory_content['memory_type']),
            ("变量数量", str(len(memory_content.get('variables', {})))),
        ]

        if 'buffer_size' in memory_content:
            memory_items.append(("缓冲区大小", str(memory_content['buffer_size'])))
        if 'memory_key' in memory_content:
            memory_items.append(("记忆键", memory_content['memory_key']))

        for key, value in memory_items:
            memory_table.add_row(key, value)

        console.print(memory_table)

        # 显示记忆变量
        variables = memory_content.get('variables', {})
        if variables and 'chat_history' in variables:
            history = variables['chat_history']
            console.print(Panel(
                f"对话历史记录: {len(history)} 条消息\n" +
                f"最近消息: {history[-1].content[:100] if history else '无'}...",
                title="💬 对话历史",
                border_style="green"
            ))

    def display_config(self):
        """显示配置信息"""
        if not self.config:
            console.print("❌ 配置未加载", style="red")
            return

        config_table = Table(title="⚙️ 当前配置", show_header=False)
        config_table.add_column("配置项", style="cyan", width=25)
        config_table.add_column("值", style="white", width=45)

        config_items = [
            ("Agent名称", self.config.agent_name),
            ("Agent类型", self.config.agent_type),
            ("LLM提供商", self.config.llm.default_provider),
            ("记忆类型", self.config.memory.memory_type),
            ("最大迭代次数", str(self.config.max_iterations)),
            ("详细输出", "开启" if self.config.verbose else "关闭"),
            ("处理解析错误", "开启" if self.config.handle_parsing_errors else "关闭"),
            ("日志级别", self.config.log_level),
            ("启用工具", ', '.join(self.config.get_enabled_tools())),
        ]

        for key, value in config_items:
            config_table.add_row(key, value)

        console.print(config_table)

    def display_stats(self):
        """显示性能统计"""
        if not self.agent:
            console.print("❌ Agent未初始化", style="red")
            return

        stats = self.agent.get_performance_stats()

        stats_table = Table(title="📈 性能统计", show_header=True, header_style="bold magenta")
        stats_table.add_column("指标", style="cyan", width=30)
        stats_table.add_column("数值", style="white", width=20)
        stats_table.add_column("说明", style="green", width=30)

        stats_items = [
            ("总执行次数", str(stats['total_executions']), "Agent的总调用次数"),
            ("成功执行次数", str(stats['successful_executions']), "成功完成的任务数"),
            ("失败执行次数", str(stats['failed_executions']), "失败的任务数"),
            ("成功率", f"{stats['success_rate']:.1%}", "任务成功完成的比率"),
            ("失败率", f"{stats['failure_rate']:.1%}", "任务失败的比率"),
            ("总执行时间", f"{stats['total_execution_time']:.2f}秒", "累计执行时间"),
            ("平均执行时间", f"{stats['average_execution_time']:.2f}秒", "单次任务平均耗时"),
            ("最后执行时间", stats.get('last_execution_time', '无'), "最近一次执行时间"),
        ]

        for metric, value, description in stats_items:
            stats_table.add_row(metric, value, description)

        console.print(stats_table)

    def handle_user_command(self, user_input: str) -> bool:
        """
        处理用户命令

        Args:
            user_input: 用户输入

        Returns:
            bool: 是否应该继续运行
        """
        user_input = user_input.strip()

        # 处理命令
        if user_input.lower() in ['/exit', '/quit', 'exit', 'quit', '退出']:
            return False

        elif user_input.lower() in ['/help', 'help', '帮助']:
            self.display_help()
            return True

        elif user_input.lower() in ['/examples', 'examples', '示例']:
            self.display_examples()
            return True

        elif user_input.lower() in ['/status', 'status', '状态']:
            self.display_status()
            return True

        elif user_input.lower() in ['/tools', 'tools', '工具']:
            self.display_agent_info()
            return True

        elif user_input.lower() in ['/memory', 'memory', '记忆']:
            self.display_memory_content()
            return True

        elif user_input.lower() in ['/config', 'config', '配置']:
            self.display_config()
            return True

        elif user_input.lower() in ['/stats', 'stats', '统计']:
            self.display_stats()
            return True

        elif user_input.lower() in ['/clear', 'clear', '清空']:
            if self.agent:
                self.agent.clear_memory()
                console.print("🧹 对话记忆已清空", style="green")
            return True

        elif user_input.lower() in ['/reset', 'reset', '重置']:
            if self.agent:
                self.agent.reset_agent()
                console.print("🔄 Agent已重置", style="green")
            return True

        elif user_input.startswith('/'):
            console.print(f"❌ 未知命令: {user_input}", style="red")
            console.print("输入 '/help' 查看可用命令", style="yellow")
            return True

        # 处理普通对话
        return self.process_conversation(user_input)

    def process_conversation(self, user_input: str) -> bool:
        """
        处理普通对话

        Args:
            user_input: 用户输入

        Returns:
            bool: 是否继续运行
        """
        if not self.agent:
            console.print("❌ Agent未初始化", style="red")
            return True

        try:
            # 显示用户输入
            console.print(f"\n💬 你: {user_input}", style="blue")

            # 执行Agent
            with console.status("[bold green]🤖 AI Agent正在思考中...", spinner="dots"):
                response = self.agent.run(user_input)

            # 显示Agent响应
            console.print(f"\n🤖 AI Agent: {response}", style="green")

            return True

        except KeyboardInterrupt:
            console.print("\n⚠️ 对话被中断", style="yellow")
            return True

        except Exception as e:
            console.print(f"\n❌ 处理失败: {str(e)}", style="red")
            logger.error(f"对话处理失败: {e}")
            return True

    def run(self):
        """运行主程序"""
        try:
            # 显示欢迎界面
            self.display_welcome_screen()

            # 初始化Agent
            self.initialize_agent()

            # 显示开始提示
            console.print("\n" + Panel(
                "🎉 Agent已准备就绪！\n\n"
                "💬 输入你的问题开始对话\n"
                "📚 输入 '/help' 查看可用命令\n"
                "🚪 输入 '/exit' 退出程序",
                title="准备开始",
                border_style="green"
            ))

            # 主循环
            self.is_running = True
            while self.is_running:
                try:
                    user_input = Prompt.ask("\n💬 你", default="", console=console)
                    if not user_input.strip():
                        continue

                    self.is_running = self.handle_user_command(user_input)

                except KeyboardInterrupt:
                    console.print("\n\n👋 再见！", style="yellow")
                    break

                except EOFError:
                    console.print("\n\n👋 再见！", style="yellow")
                    break

        except Exception as e:
            console.print(f"\n❌ 程序运行错误: {str(e)}", style="red")
            logger.error(f"程序运行错误: {e}")
            sys.exit(1)


def main():
    """主函数"""
    try:
        # 设置日志
        setup_logging(level="INFO", rich_format=True)

        # 创建并运行Demo
        demo = LangChainAgentDemo()
        demo.run()

    except KeyboardInterrupt:
        console.print("\n\n👋 程序被用户中断，再见！", style="yellow")
        sys.exit(0)

    except Exception as e:
        console.print(f"\n❌ 程序启动失败: {str(e)}", style="red")
        logger.error(f"程序启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()