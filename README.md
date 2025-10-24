# 🤖 AI Agent Demo

一个多语言AI Agent实现项目，展示如何使用不同编程语言构建智能代理系统。

## 项目概述

本项目包含两个完整的AI Agent实现：

- **Python版本** - 使用丰富的AI生态系统，适合快速原型开发
- **TypeScript/Node.js版本** - 提供强类型安全，适合生产环境

## 核心功能

### 🧠 智能对话
- 支持多轮对话，保持上下文连贯性
- 智能理解用户意图，选择合适的工具
- 支持多种LLM提供商

### 🛠️ 丰富的工具集
- **计算器** - 数学运算支持
- **网络搜索** - 实时信息获取
- **天气查询** - 全球天气信息
- **日期时间** - 时间计算和格式化
- **文本处理** - 字数统计、格式转换等

### 💾 智能记忆管理
- **短期记忆** - 对话上下文管理
- **长期记忆** - 重要信息持久化
- **情景记忆** - 特定事件和场景记忆

### 🔄 多LLM支持
- OpenAI (GPT-3.5, GPT-4)
- Anthropic Claude
- Google Gemini
- 易于扩展新提供商

## 快速开始

### Python版本

1. **环境准备**
   ```bash
   cd python
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，填入你的API密钥
   ```

3. **运行Agent**
   ```bash
   python main.py
   ```

### TypeScript版本

1. **环境准备**
   ```bash
   cd typescript
   npm install
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，填入你的API密钥
   ```

3. **编译并运行**
   ```bash
   npm run build
   npm start

   # 或者开发模式
   npm run dev
   ```

## 配置说明

### 必需的API密钥

- `OPENAI_API_KEY` - OpenAI API密钥
- `ANTHROPIC_API_KEY` - Anthropic API密钥

### 可选配置

- `GOOGLE_API_KEY` - Google Gemini API密钥
- `SERPER_API_KEY` - 搜索引擎API密钥
- `DEFAULT_LLM` - 默认LLM提供商 (openai/anthropic/google)
- `MAX_STEPS` - 最大执行步骤数
- `MEMORY_SIZE` - 记忆容量

## 使用示例

启动Agent后，你可以直接输入问题或任务：

```
💬 你: 计算 123 * 456 + 789

🤖 AI Agent: 计算结果为 56,487

💬 你: 搜索 TypeScript 异步编程最佳实践

🤖 AI Agent: 我帮你搜索了相关信息... [搜索结果摘要]

💬 你: 查询北京天气

🤖 AI Agent: 北京当前天气：温度15°C，湿度65%，晴朗
```

## 项目结构

```
ai-agent-demo/
├── python/                 # Python实现
│   ├── agent/             # Agent核心逻辑
│   ├── llm/              # LLM提供商
│   ├── memory/            # 记忆管理
│   ├── tools/             # 工具集
│   ├── models/            # 数据模型
│   ├── config.py          # 配置管理
│   ├── main.py           # 主程序入口
│   └── requirements.txt   # 依赖清单
├── typescript/           # TypeScript实现
│   ├── src/
│   │   ├── agent/        # Agent核心逻辑
│   │   ├── llm/         # LLM提供商
│   │   ├── memory/       # 记忆管理
│   │   ├── tools/        # 工具集
│   │   ├── models/       # 类型定义
│   │   ├── config/       # 配置管理
│   │   └── index.ts      # 主程序入口
│   ├── package.json       # 项目配置
│   └── tsconfig.json     # TypeScript配置
├── ai-agent-architecture.md  # 架构设计文档
└── README.md             # 项目说明
```

## 技术对比

### Python版本优势
- ✅ 丰富的AI/ML生态系统
- ✅ 简洁易读的语法
- ✅ 快速原型开发
- ✅ 活跃的开源社区

### TypeScript版本优势
- ✅ 强类型安全，减少运行时错误
- ✅ 优秀的异步处理能力
- ✅ 丰富的NPM生态系统
- ✅ 前后端统一技术栈

## 扩展开发

### 添加新工具

**Python版本：**
```python
from models.base import BaseTool, ToolResult

class CustomTool(BaseTool):
    name = "custom_tool"
    description = "自定义工具描述"
    parameters = {
        "type": "object",
        "properties": {
            "input": {"type": "string", "description": "输入参数"}
        },
        "required": ["input"]
    }

    async def execute(self, input: str, **kwargs) -> ToolResult:
        # 实现工具逻辑
        return ToolResult(
            tool_name=self.name,
            success=True,
            result=f"处理结果: {input}"
        )
```

**TypeScript版本：**
```typescript
import { BaseTool, ToolResult } from '@/models/base';

export class CustomTool extends BaseTool {
  name = 'custom_tool';
  description = '自定义工具描述';
  parameters = {
    type: 'object',
    properties: {
      input: { type: 'string', description: '输入参数' }
    },
    required: ['input']
  };

  async execute(args: { input: string }): Promise<ToolResult> {
    // 实现工具逻辑
    return {
      tool_name: this.name,
      success: true,
      result: `处理结果: ${args.input}`,
      execution_time: 0
    };
  }
}
```

## 学习建议

### 1. 熟悉基础架构
- 理解Agent的三个核心组件：Planner、Executor、Memory Manager
- 了解消息流和工具调用机制
- 掌握记忆管理的工作原理

### 2. 实践工具开发
- 从简单的工具开始，如文本处理工具
- 逐步实现复杂的工具，如数据库操作工具
- 学会处理工具调用的错误和异常

### 3. LLM集成
- 理解不同LLM提供商的API差异
- 学会处理API限制和错误
- 掌握提示词工程基础

### 4. 高级特性
- 实现自定义记忆策略
- 添加Agent之间的协作功能
- 集成更多第三方服务

## 故障排除

### 常见问题

1. **API密钥错误**
   - 确保.env文件中的API密钥正确
   - 检查API密钥的权限和配额

2. **依赖安装失败**
   - Python: 使用虚拟环境，确保pip版本最新
   - TypeScript: 清除node_modules后重新npm install

3. **内存溢出**
   - 调整MEMORY_SIZE配置
   - 检查记忆清理策略

4. **工具调用超时**
   - 增加TIMEOUT配置
   - 检查网络连接和API状态

### 调试技巧

**Python版本：**
```python
# 启用详细日志
export LOG_LEVEL=DEBUG
python main.py
```

**TypeScript版本：**
```bash
# 启用调试模式
npm run dev -- --debug
```

## 贡献指南

欢迎提交Issue和Pull Request！

### 开发环境设置
1. Fork项目到你的GitHub账户
2. Clone到本地并创建新分支
3. 安装依赖并配置开发环境
4. 编写代码并添加测试
5. 提交Pull Request

### 代码规范
- Python: 遵循PEP 8，使用black格式化
- TypeScript: 使用ESLint和Prettier

## 许可证

MIT License - 详见LICENSE文件

## 致谢

感谢以下开源项目和社区的支持：
- OpenAI、Anthropic、Google提供的LLM服务
- LangChain和Vercel AI SDK的设计灵感
- Rich库（Python）和Chalk库（TypeScript）的终端美化

---

🎉 **开始你的AI Agent开发之旅吧！**

如果你遇到任何问题或有改进建议，请随时提交Issue。Happy Coding! 🚀