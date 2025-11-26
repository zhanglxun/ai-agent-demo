#!/usr/bin/env python3
"""
统一版本的主启动脚本
适配不同版本的 pydantic 和 LangChain
"""

import os
import sys
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def check_pydantic_version():
    """检查pydantic版本"""
    try:
        import pydantic
        print(f"✅ pydantic 版本: {pydantic.VERSION}")
        return True
    except ImportError:
        print("❌ pydantic 未安装，请安装: pip install pydantic")
        return False

def check_langchain_version():
    """检查LangChain版本"""
    try:
        import langchain
        print(f"✅ LangChain 版本: {langchain.__version__}")
        return True
    except ImportError:
        print("❌ LangChain 未安装")
        return False

def setup_environment():
    """设置环境变量"""
    # 首先尝试加载 .env 文件
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ .env 文件加载成功")
    except ImportError:
        print("⚠ python-dotenv 未安装，跳过 .env 文件加载")
    except Exception as e:
        print(f"⚠ .env 文件加载失败: {e}")

    # 检查API密钥
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("⚠ 未设置 OPENAI_API_KEY 环境变量")
        print("请设置: export OPENAI_API_KEY=your_api_key_here")
        print("或者创建 .env 文件并填入API密钥")
        return False

    print("✅ 环境检查完成")
    print(f"✅ API密钥获取成功: {'已配置' if api_key else '未配置'}")
    return True

def create_simple_agent():
    """创建简化版Agent"""
    try:
        # 检查模块导入
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, AIMessage

        print("✅ 核心模块导入成功")

        # 获取API密钥
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("❌ 无法获取API密钥")
            return None

        # 简化版Agent类
        class UnifiedAgent:
            def __init__(self, api_key):
                self.llm = ChatOpenAI(
                    api_key=api_key,
                    model="gpt-3.5-turbo",
                    temperature=0.7
                )
                print("✅ 简化版Agent初始化完成")

            def run(self, user_input):
                messages = [
                    HumanMessage(content=user_input)
                ]
                try:
                    response = self.llm.invoke(messages)
                    return response.content
                except Exception as e:
                    return f"❌ 处理失败: {e}"

        agent = UnifiedAgent(api_key)
        return agent

    except ImportError as e:
        print(f"❌ 简化版Agent创建失败: {e}")
        return None

def main():
    """主函数"""
    print("🚀 启动统一版 LangChain Agent")
    print("=" * 60)

    # 环境检查
    print("🔍 检查环境...")
    if not setup_environment():
        sys.exit(1)

    # 版本检查
    print("🔍 检查依赖...")
    pydantic_ok = check_pydantic_version()
    langchain_ok = check_langchain_version()

    if not pydantic_ok or not langchain_ok:
        print("❌ 依赖检查失败，请安装必要的包")
        sys.exit(1)

    # 创建Agent
    print("🤖 创建简化版Agent...")
    agent = create_simple_agent()

    if not agent:
        print("❌ Agent创建失败")
        sys.exit(1)

    print("✅ Agent创建成功！")
    print("=" * 60)

    # 交互循环
    print("💬 开始对话...")
    while True:
        try:
            user_input = input("\n💬 您: ").strip()

            if user_input.lower() in ['exit', 'quit', '退出']:
                print("👋 再见！")
                break

            if user_input:
                response = agent.run(user_input)
                print(f"🤖 AI: {response}")

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 处理错误: {e}")

if __name__ == "__main__":
    main()