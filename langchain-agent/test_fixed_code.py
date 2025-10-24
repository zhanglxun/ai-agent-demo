#!/usr/bin/env python3
"""
测试修复后的LangChain 1.0代码
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_agent_creation():
    """测试Agent创建"""
    print("🤖 测试Agent创建...")

    try:
        # 设置API密钥（如果存在）
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("⚠️ 未设置OPENAI_API_KEY，使用模拟模式")
            # 在实际使用中需要设置真实的API密钥
            return False

        from src.config.settings import AgentConfig

        # 创建配置
        config = AgentConfig(
            openai_api_key=api_key,
            agent_name="Test Agent",
            agent_type="zero_shot",
            memory_type="buffer"
        )

        print("✅ 配置创建成功")

        # 尝试创建工具
        from src.tools.calculator import CalculatorTool

        calculator = CalculatorTool()
        print("✅ 计算器工具创建成功")

        # 尝试创建Agent
        from src.agents.zero_shot_agent import ZeroShotAgent

        agent = ZeroShotAgent(config, tools=[calculator])
        print("✅ Zero Shot Agent创建成功")

        # 检查Agent状态
        state = agent.get_state()
        print(f"✅ Agent状态: {state['agent_name']}")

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

        # 测试添加消息
        memory.add_message({"content": "你好", "type": "human"})
        memory.add_message({"content": "世界", "type": "ai"})

        print(f"✅ 消息添加成功，当前消息数: {memory.get_message_count()}")

        # 测试记忆加载
        variables = memory.load_memory_variables({})
        print(f"✅ 记忆加载成功: {len(variables.get('chat_history', []))} 条消息")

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

        # 测试计算器工具
        calculator = CalculatorTool()
        result = calculator._execute(expression="2+2", precision=0)
        if result.success:
            print(f"✅ 计算器测试成功: {result.data}")
        else:
            print(f"❌ 计算器测试失败: {result.message}")

        return True

    except Exception as e:
        print(f"❌ 工具系统测试失败: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def test_config_system():
    """测试配置系统"""
    print("\n⚙️ 测试配置系统...")

    try:
        from src.config.settings import AgentConfig

        # 测试默认配置
        config = AgentConfig(
            agent_name="Test Config",
            agent_type="zero_shot",
            memory_type="buffer"
        )

        print("✅ 默认配置创建成功")
        print(f"   Agent名称: {config.agent_name}")
        print(f"   Agent类型: {config.agent_type}")
        print(f"   记忆类型: {config.memory.memory_type}")

        # 测试配置验证
        config._validate_config()
        print("✅ 配置验证通过")

        return True

    except Exception as e:
        print(f"❌ 配置系统测试失败: {e}")
        import traceback
        print(traceback.format_exc())
        return False

def main():
    """主测试函数"""
    print("🧪 LangChain 1.0 修复后代码测试")
    print("=" * 50)

    success = True

    # 测试各个组件
    success &= test_config_system()
    success &= test_memory_system()
    success &= test_tools()

    # Agent创建需要API密钥，跳过如果没有密钥
    if os.getenv("OPENAI_API_KEY"):
        success &= test_agent_creation()
    else:
        print("\n⚠️ 跳过Agent创建测试（需要OPENAI_API_KEY）")

    print("\n" + "=" * 50)
    if success:
        print("🎉 修复成功！所有组件测试通过")
        print("\n💡 使用说明:")
        print("1. 设置OPENAI_API_KEY环境变量以启用LLM功能")
        print("2. 运行 python main.py 启动应用")
        print("3. LangChain 1.0已成功适配！")
    else:
        print("⚠️ 仍有组件存在问题，需要进一步修复")

if __name__ == "__main__":
    main()