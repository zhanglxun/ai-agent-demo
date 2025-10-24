# Claude.md

这是一个AI Agent示例项目，展示如何使用不同语言开发智能代理。

## 项目概述

本项目包含三个不同语言版本的AI Agent实现：
- Python版本（推荐初学者使用）
- TypeScript/Node.js版本（适合Web集成）
- Go版本（适合高性能场景）

## 功能特性

- 🤖 多LLM支持（OpenAI、Claude、Gemini等）
- 🛠️ 丰富的工具集成（搜索、计算、文件操作等）
- 💾 智能记忆管理
- 🔄 异步任务处理
- ⚙️ 灵活的配置系统

## 快速开始

### Python版本
```bash
cd python
pip install -r requirements.txt
python main.py
```

### TypeScript版本
```bash
cd typescript
npm install
npm start
```

### Go版本
```bash
cd go
go mod tidy
go run main.go
```

## 配置

复制 `.env.example` 到 `.env` 并填入你的API密钥：

```env
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_claude_key
```

## 架构说明

见 [ai-agent-architecture.md](./ai-agent-architecture.md)