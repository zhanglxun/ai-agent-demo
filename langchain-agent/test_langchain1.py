#!/usr/bin/env python3
"""
简化的LangChain 1.0测试脚本
"""

def test_basic_imports():
    """测试基本导入"""
    print("🔍 测试LangChain 1.0基本导入...")

    # 基础包
    try:
        import langchain
        print(f"✅ LangChain版本: {langchain.__version__}")
    except Exception as e:
        print(f"❌ LangChain导入失败: {e}")
        return False

    # 核心组件
    try:
        from langchain_core.tools import BaseTool
        from langchain_core.prompts import PromptTemplate
        from langchain_core.language_models.chat_models import BaseChatModel
        print("✅ 核心组件导入成功")
    except Exception as e:
        print(f"❌ 核心组件导入失败: {e}")
        return False

    # OpenAI
    try:
        from langchain_openai import ChatOpenAI
        print("✅ OpenAI集成成功")
    except Exception as e:
        print(f"❌ OpenAI集成失败: {e}")
        return False

    # Agent相关
    try:
        from langchain.agents import create_agent
        print("✅ 新版Agent导入成功")
    except Exception as e:
        print(f"❌ 新版Agent导入失败: {e}")

    # 工具相关
    try:
        from langchain_core.tools import tool
        print("✅ 工具装饰器导入成功")
    except Exception as e:
        print(f"❌ 工具装饰器导入失败: {e}")

    return True

def test_simple_agent():
    """测试简单Agent创建"""
    print("\n🤖 测试简单Agent创建...")

    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.tools import tool
        from langchain.agents import create_agent

        # 创建一个简单的工具
        @tool
        def test_tool(message: str) -> str:
            """测试工具"""
            return f"工具收到消息: {message}"

        # 创建LLM（使用虚拟的API密钥）
        llm = ChatOpenAI(model="gpt-3.5-turbo", api_key="test_key")

        # 创建Agent
        agent = create_agent(
            model="gpt-3.5-turbo",
            tools=[test_tool],
            system_prompt="你是一个测试助手"
        )

        print("✅ Agent创建成功（类型: {})", type(agent).__name__)
        return True

    except Exception as e:
        print(f"❌ Agent创建失败: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def test_memory_solutions():
    """测试记忆解决方案"""
    print("\n💾 测试记忆解决方案...")

    # 尝试从不同路径导入记忆
    memory_options = [
        ("langchain.memory", "传统路径"),
        ("langchain_core.memory", "Core路径"),
        ("langchain_community.memory", "社区路径"),
        ("langchain_classic.memory", "Classic路径"),
    ]

    working_memory = None
    for module_path, description in memory_options:
        try:
            module = __import__(module_path, fromlist=['ConversationBufferMemory'])
            ConversationBufferMemory = module.ConversationBufferMemory
            working_memory = ConversationBufferMemory()
            print(f"✅ {description}: ConversationBufferMemory导入成功")
            break
        except Exception as e:
            print(f"❌ {description}: {e}")

    if working_memory:
        print("✅ 记忆系统可用")
        return True
    else:
        print("⚠️ 传统记忆系统不可用，需要自定义实现")
        return False

def main():
    """主测试函数"""
    print("🧪 LangChain 1.0 兼容性测试")
    print("=" * 50)

    success = True
    success &= test_basic_imports()
    success &= test_memory_solutions()
    success &= test_simple_agent()

    print("\n" + "=" * 50)
    if success:
        print("🎉 测试通过！LangChain 1.0基本功能可用")
    else:
        print("⚠️ 测试发现问题，需要修复API兼容性")

    return success

if __name__ == "__main__":
    main()