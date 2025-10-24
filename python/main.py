"""
AI Agent主程序入口
提供命令行交互界面
"""
import asyncio
import sys
import os
from typing import Optional
import rich.console
import rich.panel
import rich.prompt
import rich.table
import rich.markdown
from rich.console import Console
from rich.prompt import Prompt
from rich.markdown import Markdown

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent.core import AIAgent
from config import settings


class AgentCLI:
    """Agent命令行界面"""

    def __init__(self):
        self.console = Console()
        self.agent: Optional[AIAgent] = None
        self.session_active = False

    async def initialize_agent(self):
        """初始化Agent"""
        try:
            self.console.print("🤖 正在初始化AI Agent...", style="blue")

            # 创建Agent实例
            self.agent = AIAgent()

            self.console.print("✅ AI Agent初始化成功！", style="green")
            self.console.print(f"📋 可用工具: {', '.join(self.agent.get_available_tools())}")
            self.console.print(f"🧠 LLM提供商: {settings.DEFAULT_LLM}")
            self.console.print(f"📝 记忆容量: {settings.MEMORY_SIZE}")

        except Exception as e:
            self.console.print(f"❌ 初始化失败: {str(e)}", style="red")
            raise

    def show_welcome(self):
        """显示欢迎信息"""
        welcome_text = """
# 🤖 AI Agent Demo

欢迎使用AI Agent！这是一个多语言AI代理演示项目。

## 功能特性
- 🧠 智能对话和推理
- 🛠️ 多种工具支持（计算、搜索、天气等）
- 💾 智能记忆管理
- 🔄 多LLM提供商支持

## 可用命令
- 直接输入消息与Agent对话
- `/help` - 显示帮助信息
- `/tools` - 显示可用工具
- `/state` - 查看Agent状态
- `/memory` - 查看记忆摘要
- `/reset` - 重置Agent状态
- `/exit` - 退出程序

## 开始对话
请输入你的问题或任务，Agent会智能选择工具来帮助你。
        """

        self.console.print(Markdown(welcome_text))
        self.console.print("-" * 60)

    async def handle_command(self, user_input: str) -> bool:
        """处理命令"""
        if not user_input.startswith('/'):
            return False

        command = user_input[1:].lower().strip()

        if command in ["help", "h"]:
            self.show_help()
        elif command == "tools":
            await self.show_tools()
        elif command == "state":
            await self.show_state()
        elif command == "memory":
            await self.show_memory()
        elif command == "reset":
            await self.reset_agent()
        elif command in ["exit", "quit", "q"]:
            await self.shutdown()
            return True
        else:
            self.console.print(f"❌ 未知命令: {command}", style="red")
            self.console.print("输入 `/help` 查看可用命令")

        return True

    def show_help(self):
        """显示帮助信息"""
        help_text = """
## 可用命令

| 命令 | 描述 |
|------|------|
| `/help` | 显示此帮助信息 |
| `/tools` | 显示可用工具列表 |
| `/state` | 查看Agent当前状态 |
| `/memory` | 查看记忆管理摘要 |
| `/reset` | 重置Agent状态（保留长期记忆） |
| `/exit` | 退出程序 |

## 示例对话

- `计算 123 * 456 + 789`
- `搜索 Python 异步编程`
- `查询 北京天气`
- `现在是什么时间`
- `统计这段文字的字数：Hello World!`
        """

        self.console.print(Markdown(help_text))

    async def show_tools(self):
        """显示可用工具"""
        if not self.agent:
            return

        tools = self.agent.get_available_tools()

        table = rich.table.Table(title="🛠️ 可用工具")
        table.add_column("工具名称", style="cyan")
        table.add_column("描述", style="green")

        tool_descriptions = {
            "calculator": "数学计算器，支持各种数学运算",
            "web_search": "网络搜索，获取最新信息",
            "weather": "天气查询，支持全球城市",
            "datetime": "日期时间工具",
            "text_processing": "文本处理工具"
        }

        for tool in tools:
            description = tool_descriptions.get(tool, "自定义工具")
            table.add_row(tool, description)

        self.console.print(table)

    async def show_state(self):
        """显示Agent状态"""
        if not self.agent:
            return

        state = await self.agent.get_state()

        state_text = f"""
## 🤖 Agent状态

- **当前步骤**: {state['current_step']}/{state['max_steps']}
- **对话消息数**: {len(state['messages'])}
- **完成任务**: {'是' if state['is_completed'] else '否'}

## 📊 记忆摘要
- **短期记忆**: {state['memory_summary']['total_short_term']} 条
- **长期记忆**: {state['memory_summary']['total_long_term']} 条
- **情景记忆**: {state['memory_summary']['total_episodic']} 条

## 🏷️ 最近主题
"""

        themes = state['memory_summary']['recent_themes']
        if themes:
            for theme, count in themes:
                state_text += f"- {theme}: {count}次\n"
        else:
            state_text += "- 暂无主题数据\n"

        self.console.print(Markdown(state_text))

    async def show_memory(self):
        """显示记忆摘要"""
        if not self.agent:
            return

        summary = await self.agent.memory_manager.compress_memory()

        memory_text = f"""
## 💾 记忆管理摘要

### 📈 记忆统计
- **短期记忆**: {summary['total_short_term']} 条
- **长期记忆**: {summary['total_long_term']} 条
- **情景记忆**: {summary['total_episodic']} 条

### 🏷️ 最近主题
"""

        if summary['recent_themes']:
            for theme, count in summary['recent_themes']:
                memory_text += f"- **{theme}**: {count}次\n"
        else:
            memory_text += "- 暂无主题数据\n"

        memory_text += "\n### 📌 重要事实\n"

        if summary['important_facts']:
            for i, fact in enumerate(summary['important_facts'], 1):
                memory_text += f"{i}. {fact}\n"
        else:
            memory_text += "- 暂无重要事实\n"

        self.console.print(Markdown(memory_text))

    async def reset_agent(self):
        """重置Agent"""
        if not self.agent:
            return

        self.console.print("🔄 正在重置Agent状态...", style="yellow")
        await self.agent.reset()
        self.console.print("✅ Agent状态已重置", style="green")

    async def shutdown(self):
        """关闭程序"""
        self.console.print("👋 正在关闭AI Agent...", style="yellow")
        self.session_active = False

    async def chat_loop(self):
        """主对话循环"""
        self.session_active = True

        while self.session_active:
            try:
                # 获取用户输入
                user_input = Prompt.ask("\n💬 你", default="").strip()

                if not user_input:
                    continue

                # 检查是否为命令
                if await self.handle_command(user_input):
                    continue

                # 处理普通消息
                self.console.print("🤔 正在思考...")

                # 显示加载动画
                with self.console.status("AI Agent正在处理..."):
                    response = await self.agent.process_message(user_input, self.console)

                # 显示响应
                self.console.print(f"\n🤖 AI Agent:", style="blue")
                self.console.print(rich.panel.Panel(response, border_style="blue"))

            except KeyboardInterrupt:
                self.console.print("\n\n⚠️  检测到中断信号", style="yellow")
                if Prompt.ask("是否要退出程序？", choices=["y", "n"], default="n") == "y":
                    break
                continue
            except Exception as e:
                self.console.print(f"❌ 发生错误: {str(e)}", style="red")
                continue

    async def run(self):
        """运行主程序"""
        try:
            # 显示欢迎信息
            self.show_welcome()

            # 初始化Agent
            await self.initialize_agent()

            # 开始对话循环
            await self.chat_loop()

        except KeyboardInterrupt:
            self.console.print("\n\n👋 再见！", style="green")
        except Exception as e:
            self.console.print(f"❌ 程序异常退出: {str(e)}", style="red")
        finally:
            self.console.print("程序已退出", style="dim")


async def main():
    """主函数"""
    cli = AgentCLI()
    await cli.run()


if __name__ == "__main__":
    asyncio.run(main())