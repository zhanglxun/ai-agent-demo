#!/usr/bin/env python3
"""
测试导入脚本 - 逐步检查LangChain 1.0兼容性问题
"""

import sys
import traceback

def test_import(module_name, description=""):
    """测试模块导入"""
    try:
        exec(f"import {module_name}")
        print(f"✅ {module_name} - {description}")
        return True
    except Exception as e:
        print(f"❌ {module_name} - 错误: {e}")
        print(f"   详细错误: {traceback.format_exc()}")
        return False

def main():
    print("🔍 开始测试LangChain 1.0导入...")
    print(f"Python版本: {sys.version}")

    # 测试基础导入
    print("\n📦 测试基础模块导入:")
    test_import("langchain", "LangChain核心包")
    test_import("langchain_core", "LangChain核心")
    test_import("langchain_community", "LangChain社区包")
    test_import("langchain_openai", "LangChain OpenAI集成")

    # 测试核心组件
    print("\n🧠 测试核心组件:")
    test_import("langchain_core.tools", "工具基类")
    test_import("langchain_core.prompts", "提示词模板")
    test_import("langchain_core.memory", "记忆系统")
    test_import("langchain.agents", "Agent系统")

    # 测试具体组件
    print("\n🛠️ 测试具体组件:")
    test_import("langchain_core.language_models.chat_models", "聊天模型基类")
    test_import("langchain_core.agents", "Agent核心")

    # 测试传统导入（可能已失效）
    print("\n⚠️ 测试传统导入（可能需要更新）:")
    test_import("langchain.memory", "传统记忆模块")
    test_import("langchain.schema", "传统Schema模块")
    test_import("langchain.tools", "传统工具模块")
    test_import("langchain.prompts", "传统提示词模块")
    test_import("langchain.chat_models.base", "传统聊天模型")

    # 测试Agent相关
    print("\n🤖 测试Agent相关:")
    test_import("langchain.agents", "Agent主模块")

    try:
        from langchain.agents import initialize_agent, AgentType
        print("✅ initialize_agent, AgentType - Agent初始化")
    except Exception as e:
        print(f"❌ Agent初始化导入失败: {e}")

    # 测试工具相关
    print("\n🔧 测试工具相关:")
    try:
        from langchain_core.tools import BaseTool
        print("✅ BaseTool - 工具基类")
    except Exception as e:
        print(f"❌ BaseTool导入失败: {e}")

    # 测试记忆相关
    print("\n💾 测试记忆相关:")
    try:
        from langchain.memory import ConversationBufferMemory
        print("✅ ConversationBufferMemory - 对话缓冲记忆")
    except Exception as e:
        print(f"❌ ConversationBufferMemory导入失败: {e}")

    # 测试OpenAI相关
    print("\n🤖 测试OpenAI相关:")
    try:
        from langchain_openai import ChatOpenAI
        print("✅ ChatOpenAI - OpenAI聊天模型")
    except Exception as e:
        print(f"❌ ChatOpenAI导入失败: {e}")

if __name__ == "__main__":
    main()