# 🚀 快速开始指南

本指南将帮助你快速上手AI Agent Demo项目。

## 第一步：选择版本

### 推荐：Python版本（适合初学者）
- ✅ 学习曲线平缓
- ✅ 丰富的AI库生态
- ✅ 快速原型开发
- ✅ 大量学习资源

### 进阶：TypeScript版本（适合生产环境）
- ✅ 强类型安全
- ✅ 更好的性能
- ✅ 现代开发体验
- ✅ 便于团队协作

## 第二步：环境准备

### Python版本

1. **安装Python（3.8+）**
   ```bash
   # 检查Python版本
   python --version

   # 如果版本过低，请升级到3.8+
   ```

2. **创建项目环境**
   ```bash
   cd ai-agent-demo/python
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

### TypeScript版本

1. **安装Node.js（18+）**
   ```bash
   # 检查Node.js版本
   node --version
   npm --version

   # 如果没有安装，从 https://nodejs.org 下载
   ```

2. **安装项目依赖**
   ```bash
   cd ai-agent-demo/typescript
   npm install
   ```

## 第三步：配置API密钥

### 获取必要的API密钥

1. **OpenAI API Key**（必需）
   - 访问 https://platform.openai.com/
   - 注册账户并创建API Key
   - 免费额度有限，建议设置预算提醒

2. **Anthropic API Key**（必需）
   - 访问 https://console.anthropic.com/
   - 注册账户并获取API Key
   - Claude 3有免费试用额度

3. **可选服务**
   - Google AI Studio：用于Gemini模型
   - Serper：用于网络搜索功能

### 配置环境变量

**Python版本：**
```bash
cd python
cp .env.example .env
# 编辑 .env 文件
```

**TypeScript版本：**
```bash
cd typescript
cp .env.example .env
# 编辑 .env 文件
```

在`.env`文件中填入你的API密钥：
```env
OPENAI_API_KEY=你的OpenAI密钥
ANTHROPIC_API_KEY=你的Anthropic密钥
```

## 第四步：运行和测试

### Python版本

```bash
python main.py
```

你将看到类似这样的输出：
```
🤖 正在初始化AI Agent...
✅ AI Agent初始化成功！
📋 可用工具: calculator, web_search, weather, datetime, text_processing
🧠 LLM提供商: openai
📝 记忆容量: 100
```

### TypeScript版本

```bash
npm run dev  # 开发模式
# 或
npm run build && npm start  # 生产模式
```

## 第五步：开始对话

### 基础对话示例

```
💬 你: 你好，请介绍一下自己

🤖 AI Agent: 你好！我是一个AI助手，可以帮助你完成各种任务...

💬 你: 计算 123 * 456 + 789

🤖 AI Agent: 我来帮你计算...
计算结果：56,487
```

### 工具使用示例

```
💬 你: 现在几点了？

🤖 AI Agent: 当前时间：2024-01-15 14:30:25

💬 你: 搜索 Python 异步编程

🤖 AI Agent: 正在搜索相关信息...
[显示搜索结果摘要]
```

### 记忆功能示例

```
💬 你: 我叫张三，是一名程序员

🤖 AI Agent: 很高兴认识你，张三！我会记住这个信息。

💬 你: 你还记得我的名字吗？

🤖 AI Agent: 当然记得！你叫张三，是一名程序员。
```

## 第六步：探索功能

### 可用命令

- `/help` - 显示帮助信息
- `/tools` - 查看所有可用工具
- `/state` - 查看Agent当前状态
- `/memory` - 查看记忆管理摘要
- `/reset` - 重置Agent状态
- `/exit` - 退出程序

### 高级功能

1. **多工具组合使用**
   ```
   💬 你: 帮我搜索北京的天气，然后告诉我现在和北京的时差

   🤖 AI Agent: 我会先查询北京天气，然后计算时间差...
   ```

2. **复杂问题分解**
   ```
   💬 你: 帮我分析一下Python和TypeScript在AI Agent开发中的优劣势

   🤖 AI Agent: 我会从多个角度分析这两种语言...
   ```

## 故障排除

### 常见错误和解决方案

**错误1：API密钥无效**
```
❌ 初始化失败: OpenAI API密钥无效
```
- 检查.env文件中的密钥是否正确复制
- 确认API密钥有足够的额度
- 检查是否有网络连接问题

**错误2：依赖安装失败**
```
❌ pip install 失败
```
- 确保使用Python虚拟环境
- 尝试升级pip：`pip install --upgrade pip`
- 清除pip缓存：`pip cache purge`

**错误3：模块导入错误**
```
ModuleNotFoundError: No module named 'xxx'
```
- 确认在虚拟环境中安装了所有依赖
- 检查Python路径配置
- 重新安装依赖：`pip install -r requirements.txt`

## 下一步学习建议

### 1. 深入理解代码架构
- 阅读 `ai-agent-architecture.md`
- 研究Python版本的 `agent/core.py`
- 分析TypeScript版本的类型定义

### 2. 尝试自定义工具
- 创建一个简单的计算工具
- 添加一个文件操作工具
- 集成一个新的第三方API

### 3. 扩展LLM支持
- 添加新的LLM提供商
- 实现模型切换功能
- 比较不同模型的表现

### 4. 优化记忆系统
- 实现更智能的记忆检索
- 添加记忆重要性评分
- 实现记忆的自动压缩

### 5. 高级功能实现
- 多Agent协作
- 任务规划和分解
- 人机交互界面

## 获取帮助

如果遇到问题：

1. **查看文档** - 首先阅读 `README.md`
2. **检查配置** - 确认环境变量设置正确
3. **搜索Issue** - 在GitHub页面查找类似问题
4. **提交Issue** - 详细描述你的问题
5. **社区讨论** - 在相关技术社区寻求帮助

---

🎉 **恭喜你开始了AI Agent的学习之旅！**

记住：AI Agent开发是一个迭代的过程，从简单的功能开始，逐步增加复杂性。保持好奇心，多动手实践，你很快就能开发出自己的智能助手！

需要帮助时，随时查阅文档或社区资源。Happy Coding! 🚀