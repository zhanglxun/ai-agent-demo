#!/usr/bin/env python3
"""
LangChain Agent 简化启动脚本
适配 LangChain 1.0.1 版本
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 简化的Agent实现
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


class SimpleLangChainAgent:
    """简化的LangChain Agent，适用于1.0.1版本"""

    def __init__(self, api_key: str = None):
        """初始化Agent"""
        # 获取API密钥
        if not api_key:
            api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            print("❌ 错误：未找到OpenAI API密钥")
            print("请设置环境变量 OPENAI_API_KEY 或在代码中提供")
            sys.exit(1)

        try:
            self.llm = ChatOpenAI(
                api_key=api_key,
                model="gpt-3.5-turbo",
                temperature=0.7
                max_tokens=1000
            )
            print("✅ LLM初始化成功")
        except Exception as e:
            print(f"❌ LLM初始化失败: {e}")
            sys.exit(1)

    def run(self, user_input: str) -> str:
        """运行Agent"""
        try:
            # 创建prompt模板
            prompt = ChatPromptTemplate.from_messages([
                ("system", "你是一个智能助手，能够回答各种问题并使用工具来帮助用户。"),
                ("human", "{input}")
            ])

            # 格式化prompt
            formatted_prompt = prompt.format_messages(input=user_input)

            # 调用LLM
            response = self.llm.invoke(formatted_prompt)

            return response.content

        except Exception as e:
            return f"处理失败: {str(e)}"

    def chat_loop(self):
        """交互式对话循环"""
        print("\n🤖 LangChain Agent 简化版已启动")
        print("=" * 50)

        while True:
            try:
                user_input = input("\n💬 请输入您的问题（输入 'exit' 退出）: ").strip()

                if user_input.lower() in ['exit', 'quit', '退出']:
                    print("👋 再见！")
                    break

                if not user_input:
                    continue

                print("🤔 AI正在思考...")
                response = self.run(user_input)
                print(f"🤖 AI回答: {response}")

            except KeyboardInterrupt:
                print("\n\n👋 程序被中断，再见！")
                break
            except Exception as e:
                print(f"❌ 处理错误: {e}")


def main():
    """主函数"""
    print("🚀 启动 LangChain Agent 简化版...")
    print(f"🐍 Python版本: {sys.version}")

    try:
        import langchain
        print(f"🔗 LangChain版本: {langchain.__version__}")
    except ImportError:
        print("❌ LangChain未安装")
        return

    agent = SimpleLangChainAgent()
    agent.chat_loop()


if __name__ == "__main__":
    main()