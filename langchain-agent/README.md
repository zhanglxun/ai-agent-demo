# 🤖 LangChain AI Agent Demo

一个基于LangChain框架的模块化AI Agent实现，旨在学习LangChain的核心概念和最佳实践。

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-1.0.0%2B-green)](https://python.langchain.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

## 📋 项目概述

本项目展示如何使用LangChain框架构建一个完整的AI Agent系统，采用模块化设计，易于扩展和维护。项目包含了丰富的工具集、多种Agent类型、完善的记忆管理和详细的文档。

### 🎯 主要特性

#### 🛠️ 丰富的工具集
- **计算器工具**: 支持基本算术运算和高级数学函数（三角函数、对数、指数等）
- **日期时间工具**: 时间查询、日期计算、时区转换、时间戳处理
- **文本处理工具**: 文本统计、情感分析、语言检测、格式转换、编码处理
- **网络搜索工具**: 多搜索引擎支持（DuckDuckGo、Google、Bing等）
- **天气工具**: 全球城市天气查询、多日预报、天气分析

#### 🧠 智能Agent架构
- **Zero Shot Agent**: 基于描述的简单推理，无需训练即可使用
- **ReAct Agent**: 推理-行动-观察循环，适合复杂任务处理
- **模块化设计**: 易于扩展新的Agent类型
- **统一接口**: 所有Agent都遵循相同的接口规范

#### 💾 灵活的记忆管理
- **缓冲记忆**: 简单高效的对话历史管理
- **向量记忆**: 基于向量相似度的长期记忆
- **组合记忆**: 多种记忆方式的灵活组合
- **持久化支持**: 记忆数据的保存和恢复

#### 🔧 多LLM提供商支持
- **OpenAI**: GPT系列模型集成
- **Anthropic**: Claude系列模型集成
- **统一接口**: 屏蔽不同LLM的差异
- **自动Fallback**: 主LLM失败时自动切换备用提供商

#### 📊 完善的监控和调试
- **详细日志**: 分级日志记录，支持Rich格式化输出
- **性能统计**: 执行时间、成功率等关键指标监控
- **状态监控**: 实时Agent状态和执行过程跟踪
- **调试支持**: 详细的中间步骤和错误信息

## 🏗️ 项目架构

```
langchain-agent/
├── src/                          # 源代码目录
│   ├── config/                   # 配置管理
│   │   ├── __init__.py
│   │   └── settings.py           # 配置类定义
│   ├── tools/                    # 工具系统
│   │   ├── __init__.py
│   │   ├── base.py               # 工具基类
│   │   ├── calculator.py         # 计算器工具
│   │   ├── datetime.py           # 日期时间工具
│   │   ├── text_processor.py     # 文本处理工具
│   │   ├── web_search.py         # 网络搜索工具
│   │   └── weather.py            # 天气工具
│   ├── agents/                   # Agent系统
│   │   ├── __init__.py
│   │   ├── base.py               # Agent基类
│   │   ├── zero_shot_agent.py    # Zero Shot Agent
│   │   └── react_agent.py        # ReAct Agent
│   ├── memory/                   # 记忆系统
│   │   ├── __init__.py
│   │   ├── base.py               # 记忆基类
│   │   ├── buffer_memory.py      # 缓冲记忆
│   │   └── vector_memory.py      # 向量记忆
│   ├── llm/                      # LLM提供商
│   │   ├── __init__.py
│   │   ├── base.py               # LLM基类
│   │   ├── openai_provider.py    # OpenAI提供商
│   │   └── anthropic_provider.py # Anthropic提供商
│   └── utils/                    # 工具函数
│       ├── __init__.py
│       ├── logger.py             # 日志工具
│       └── exceptions.py         # 自定义异常
├── examples/                     # 使用示例
├── tests/                        # 测试文件
├── requirements.txt              # 依赖包列表
├── .env.example                 # 环境变量示例
├── README.md                    # 项目文档
└── main.py                      # 主入口文件
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目（如果适用）
git clone <repository-url>
cd langchain-agent

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置API密钥

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入你的API密钥
# 至少需要配置一个LLM提供商的API密钥

# OpenAI配置（推荐）
OPENAI_API_KEY=your_openai_api_key_here
DEFAULT_LLM=openai

# 或 Anthropic配置
ANTHROPIC_API_KEY=your_anthropic_api_key_here
DEFAULT_LLM=anthropic
```

### 3. 运行Agent

```bash
python main.py
```

## 📖 使用指南

### 基础对话

启动程序后，你可以直接与Agent对话：

```
💬 你: 你好，请介绍一下自己
🤖 AI Agent: 你好！我是一个基于LangChain的智能助手...

💬 你: 计算 123 * 456 + 789
🤖 AI Agent: 我来帮你计算...
计算结果: 56,487
```

### 工具使用示例

#### 数学计算
```
💬 你: 计算 sin(π/2) + cos(0) + √16
🤖 AI Agent: 使用计算器工具...
计算结果: 6.000000
```

#### 时间查询
```
💬 你: 现在几点了？明天是星期几？
🤖 AI Agent: 使用日期时间工具...
当前时间: 2024-01-15 14:30:25
明天是星期二
```

#### 网络搜索
```
💬 你: 搜索 Python LangChain 最新教程
🤖 AI Agent: 使用网络搜索工具...
找到以下相关教程：
1. LangChain官方文档...
2. LangChain实战教程...
```

#### 文本处理
```
💬 你: 分析这段文字的情感：今天天气真好，我很开心！
🤖 AI Agent: 使用文本处理工具...
情感分析结果: 积极（置信度: 0.85）
关键词: 天气, 开心
```

#### 天气查询
```
💬 你: 查询北京今天的天气情况
🤖 AI Agent: 使用天气工具...
北京天气：温度15°C，湿度65%，晴朗
```

### 可用命令

在对话过程中，你可以使用以下命令：

| 命令 | 描述 | 示例 |
|------|------|------|
| `/help` | 显示帮助信息 | `/help` |
| `/examples` | 显示使用示例 | `/examples` |
| `/status` | 查看Agent状态 | `/status` |
| `/tools` | 查看可用工具 | `/tools` |
| `/memory` | 查看记忆内容 | `/memory` |
| `/config` | 查看当前配置 | `/config` |
| `/stats` | 查看性能统计 | `/stats` |
| `/clear` | 清空对话记忆 | `/clear` |
| `/reset` | 重置Agent | `/reset` |
| `/exit` | 退出程序 | `/exit` |

## ⚙️ 配置说明

### Agent配置

```python
# Agent类型选择
AGENT_TYPE=zero_shot          # 或 react

# 执行参数
MAX_STEPS=15                  # 最大执行步数
VERBOSE=true                  # 详细输出
HANDLE_PARSING_ERRORS=true    # 处理解析错误
```

### LLM配置

```python
# OpenAI配置
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_TEMPERATURE=0.7

# Anthropic配置
ANTHROPIC_API_KEY=your_key
ANTHROPIC_MODEL=claude-3-haiku-20240307
ANTHROPIC_TEMPERATURE=0.7
```

### 工具配置

```python
# 启用的工具
ENABLED_TOOLS=calculator,datetime,text_processor,web_search,weather

# 搜索配置
SEARCH_PROVIDER=duckduckgo    # 或 google, bing
SERPAPI_KEY=your_key         # Google搜索API密钥

# 天气配置
WEATHER_API_KEY=your_key     # 天气API密钥
WEATHER_PROVIDER=openweathermap # 或 mock
```

### 记忆配置

```python
# 记忆类型
MEMORY_TYPE=buffer            # 或 vector, combined
MEMORY_SIZE=2000              # 记忆容量（tokens）

# 向量记忆（可选）
ENABLE_VECTOR_MEMORY=true
VECTOR_EMBEDDING_MODEL=text-embedding-ada-002
```

## 🧠 学习重点

### LangChain核心概念

#### 1. Agents (代理)
- **ZeroShotAgent**: 基于描述的简单代理，无需训练
- **ReActAgent**: 推理-行动-观察循环的代理
- **AgentExecutor**: Agent执行器，管理Agent的执行过程

#### 2. Tools (工具)
- **BaseTool**: 工具基类，提供统一的工具接口
- **工具注册**: 自动工具发现和调用机制
- **自定义工具**: 如何创建和集成自定义工具

#### 3. Memory (记忆)
- **ConversationBufferMemory**: 对话缓冲记忆
- **VectorStoreRetrieverMemory**: 向量检索记忆
- **记忆持久化**: 记忆数据的保存和恢复

#### 4. Chains (链)
- **LLMChain**: LLM调用链
- **SequentialChain**: 顺序执行链
- **自定义链**: 创建自定义的执行链

### 架构设计原则

#### 1. 模块化设计
- 每个组件都有清晰的职责
- 组件间通过接口交互
- 易于替换和扩展

#### 2. 配置驱动
- 所有配置都通过环境变量管理
- 支持运行时配置更新
- 配置验证和错误处理

#### 3. 错误处理
- 统一的异常处理机制
- 详细的错误日志
- 自动恢复和Fallback机制

#### 4. 性能监控
- 详细的执行统计
- 性能指标追踪
- 资源使用监控

## 🔧 扩展开发

### 添加新工具

1. 继承 `BaseCustomTool` 类
2. 实现 `_execute` 方法
3. 定义输入参数模式
4. 注册到工具系统

```python
from src.tools.base import BaseCustomTool, ToolResult

class MyCustomTool(BaseCustomTool):
    name = "my_tool"
    description = "我的自定义工具"

    def _execute(self, **kwargs) -> ToolResult:
        # 实现工具逻辑
        result = do_something(kwargs)
        return ToolResult.success_result(data=result)

# 注册工具
TOOL_REGISTRY["my_tool"] = MyCustomTool
```

### 添加新Agent类型

1. 继承 `BaseAgent` 类
2. 实现 `_create_agent_executor` 方法
3. 实现 `_create_memory` 方法
4. 注册到Agent系统

```python
from src.agents.base import BaseAgent

class MyCustomAgent(BaseAgent):
    def _create_agent_executor(self):
        # 创建自定义Agent执行器
        return create_custom_agent(self.llm, self.tools, self.memory)

    def _create_memory(self, config):
        # 创建自定义记忆系统
        return CustomMemory(config)

# 注册Agent
AGENT_REGISTRY["my_agent"] = MyCustomAgent
```

### 添加新LLM提供商

1. 继承 `BaseLLMProvider` 类
2. 实现LLM接口方法
3. 处理API调用和错误
4. 注册到LLM系统

```python
from src.llm.base import BaseLLMProvider

class MyLLMProvider(BaseLLMProvider):
    def _create_llm_instance(self):
        # 创建LLM实例
        return CustomLLM(api_key=self.config.api_key)

# 注册提供商
LLM_REGISTRY["my_provider"] = MyLLMProvider
```

## 🧪 测试

```bash
# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/test_tools.py
pytest tests/test_agents.py

# 运行测试并显示覆盖率
pytest --cov=src tests/
```

## 📊 性能优化

### 1. 记忆管理优化
- 合理设置记忆容量限制
- 定期清理过期记忆
- 使用向量记忆提高检索效率

### 2. 工具调用优化
- 设置合适的超时时间
- 启用工具并行执行
- 缓存常用工具结果

### 3. LLM调用优化
- 选择合适的模型
- 调整温度参数
- 使用缓存减少API调用

## 🔍 故障排除

### 常见问题

#### 1. API密钥错误
```
❌ 初始化失败: OpenAI API密钥无效
```
**解决方案**:
- 检查 `.env` 文件中的API密钥是否正确
- 确认API密钥有足够的额度
- 检查网络连接

#### 2. 依赖安装失败
```
ModuleNotFoundError: No module named 'langchain'
```
**解决方案**:
- 确保在虚拟环境中安装依赖
- 运行 `pip install -r requirements.txt`
- 清除pip缓存：`pip cache purge`

#### 3. 工具调用错误
```
ToolExecutionError: 工具执行失败
```
**解决方案**:
- 检查工具参数格式
- 验证API密钥配置
- 查看详细错误日志

#### 4. 记忆系统错误
```
MemoryError: 记忆存储失败
```
**解决方案**:
- 检查存储路径权限
- 增加磁盘空间
- 调整记忆容量设置

### 调试技巧

#### 启用详细日志
```bash
export LOG_LEVEL=DEBUG
python main.py
```

#### 查看Agent执行过程
```python
# 在配置中启用详细输出
VERBOSE=true
SAVE_INTERMEDIATE_STEPS=true
```

#### 单步调试
```python
# 使用调试工具
import pdb; pdb.set_trace()
```

## 📚 学习资源

### 官方文档
- [LangChain官方文档](https://python.langchain.com/)
- [LangChain GitHub](https://github.com/langchain-ai/langchain)
- [LangChain快速入门](https://python.langchain.com/docs/get_started/introduction)

### 推荐教程
- [LangChain实战教程](https://python.langchain.com/docs/use_cases/)
- [Agent开发指南](https://python.langchain.com/docs/modules/agents/)
- [工具开发教程](https://python.langchain.com/docs/modules/tools/)

### 相关项目
- [LangChain示例项目](https://github.com/langchain-ai/langchain/tree/master/examples)
- [Agent应用案例](https://github.com/langchain-ai/langchain/tree/master/cookbook)

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 开发建议
1. 从简单功能开始，逐步增加复杂度
2. 编写详细的文档和注释
3. 添加相应的测试用例
4. 遵循代码规范

### 代码规范
- 遵循PEP 8规范
- 使用类型注解
- 编写详细的文档字符串
- 保持代码简洁清晰

### 提交流程
1. Fork项目
2. 创建功能分支
3. 提交代码变更
4. 编写测试用例
5. 提交Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [LangChain团队](https://github.com/langchain-ai) 提供的优秀框架
- [Rich](https://github.com/Textualize/rich) 提供的终端美化库
- 所有开源社区贡献者的支持

---

🎉 **开始你的LangChain AI Agent学习之旅吧！**

通过这个项目，你将深入理解LangChain的架构设计和实现方式，掌握AI Agent开发的最佳实践。Happy Coding! 🚀