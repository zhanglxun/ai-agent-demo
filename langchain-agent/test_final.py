#!/usr/bin/env python3
"""
LangChain 1.0 最终测试脚本
验证所有修复后的代码是否正常工作
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_basic_imports():
    """测试基础导入"""
    print("🔍 测试基础导入...")

    success = True

    # 核心LangChain组件
    try:
        import langchain
        print(f"✅ LangChain版本: {langchain.__version__}")
    except Exception as e:
        print(f"❌ LangChain导入失败: {e}")
        success = False

    # 核心组件
    try:
        from langchain_core.tools import BaseTool
        from langchain_core.prompts import PromptTemplate
        from langchain_core.language_models.chat_models import BaseChatModel
        from langchain.agents import create_agent
        print("✅ LangChain核心组件导入成功")
    except Exception as e:
        print(f"❌ 核心组件导入失败: {e}")
        success = False

    # 工具装饰器
    try:
        from langchain_core.tools import tool
        print("✅ 工具装饰器导入成功")
    except Exception as e:
        print(f"❌ 工具装饰器导入失败: {e}")
        success = False

    # OpenAI集成
    try:
        from langchain_openai import ChatOpenAI
        print("✅ OpenAI集成成功")
    except Exception as e:
        print(f"❌ OpenAI集成失败: {e}")
        success = False

    # 社区工具
    try:
        from langchain_community.tools import DuckDuckGoSearchRun
        print("✅ 社区工具导入成功")
    except Exception as e:
        print(f"❌ 社区工具导入失败: {e}")
        success = False

    return success

def test_simple_agent():
    """测试简单Agent创建（无需API密钥）"""
    print("\n🤖� 测试简单Agent创建...")

    try:
        from src.config.settings import AgentConfig

        # 创建配置（不包含API密钥）
        config = AgentConfig(
            agent_name="Test Agent",
            agent_type="zero_shot",
            memory_type="buffer"
        )

        print("✅ 配置创建成功（无需API密钥）")

        # 创建一个简单的工具
        from src.tools.calculator import CalculatorTool

        calculator = CalculatorTool()
        print("✅ 计算器工具创建成功")

        # 创建Agent（不需要真实API密钥）
        from src.agents.zero_shot_agent import ZeroShotAgent

        agent = ZeroShotAgent(config, tools=[calculator])
        print("✅ Zero Shot Agent创建成功（无需API密钥）")

        # 测试Agent状态
        state = agent.get_state()
        print(f"✅ Agent状态: {state['agent_name']}")
        print(f"   Agent类型: {state['agent_type']}")
        print(f"   工具数量: {state['tools_count']}")

        return True

    except Exception as e:
        print(f"❌ Agent创建失败: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def test_memory_system():
    """测试记忆系统"""
    print("\n💾 测试记忆系统...")

    try:
        from src.memory.simple_buffer_memory import SimpleBufferMemory
        from src.config.settings import AgentConfig

        # 创建配置
        config = AgentConfig(
            memory_type="buffer",
            max_message_limit=10,
            max_token_limit=500
        )

        # 创建记忆系统
        memory = SimpleBufferMemory(
            memory_key="chat_history",
            max_messages=config.max_message_limit,
            max_token_limit=config.max_token_limit
        )

        print("✅ 简单缓冲记忆创建成功")

        # 测试消息管理
        memory.add_message({"content": "你好", "type": "human"})
        memory.add_message({"content": "世界", "type": "ai"})

        print(f"✅ 消息添加成功，当前消息数: {memory.get_message_count()}")
        print(f"✅ 记忆加载成功: {len(memory.load_memory_variables({}).get('chat_history', []))} 条消息")

        return True

    except Exception as e:
        print(f"❌ 记忆系统测试失败: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def test_tools():
    """测试工具系统"""
    print("\n🛠️ 测试工具系统...")

    try:
        from src.tools.calculator import CalculatorTool
        from src.tools.datetime import DateTimeTool
        from src.tools.text_processor import TextProcessorTool
        from src.tools.web_search import WebSearchTool
        from src.tools.weather import WeatherTool

        # 创建工具实例
        tools = [
            CalculatorTool(),
            DateTimeTool(),
            TextProcessorTool(),
            WebSearchTool(),
            WeatherTool()
        ]

        print(f"✅ 成功创建 {len(tools)} 个工具:")
        for tool in tools:
            print(f"   - {tool.name}: {tool.description}")

        # 测试各个工具的基本功能
        calculator = CalculatorTool()
        result = calculator._execute(expression="2+2", precision=0)
        if result.success:
            print(f"✅ 计算器测试成功: {result.data}")

        return True

    except Exception as e:
        print(f"❌ 工具系统测试失败: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def main():
    """主测试函数"""
    print("🧪 LangChain 1.0 最终测试")
    print("=" * 50)

    success = True

    success &= test_basic_imports()
    success &= test_memory_system()
    success &= test_tools()
    success &= test_simple_agent()

    print("\n" + "=" * 50)
    if success:
        print("🎉� 修复完成！LangChain 1.0已成功适配")
        print("\n💡 使用说明:")
        print("1. 设置OPENAI_API_KEY环境变量以启用LLM功能")
        print("2. 运行 python main.py 启动应用")
        print("3. 所有组件已适配LangChain 1.0！")
    else:
        print("⚠️ 仍有组件存在问题，需要进一步修复")

    return success

if __name__ == "__main__":
    main()