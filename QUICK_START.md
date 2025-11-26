# LangChain Agent 快速启动指南

## 🚀 快速开始

### 第一步：配置API密钥

```bash
# 方法1: 复制模板文件
cp .env.template .env

# 方法2: 直接创建环境变量文件
cat > .env << 'EOF'
OPENAI_API_KEY=your_actual_api_key_here
EOF

# 方法3: 临时设置环境变量
export OPENAI_API_KEY=your_actual_api_key_here
```

### 第二步：选择启动方式

#### 🔄 选项1：统一简化版本
```bash
python UNIFIED_MAIN.py
```
- ✅ 自动处理所有版本兼容性问题
- ✅ 统一的API调用方式
- ✅ 详细的错误提示和诊断
- ✅ 最稳定可靠

#### 🔄 选项2：原始复杂版本
```bash
python main.py
```
- ⚠ 需要解决版本兼容性问题
- ⚠ 可能会遇到导入错误
- ⚠ 需要手动修复依赖

### 第三步：常见问题解决

#### ❌ 如果遇到 "OPENAI_API_KEY 未设置"
```bash
# 确认环境变量
echo $OPENAI_API_KEY

# 重新设置环境变量
export OPENAI_API_KEY=sk-your-actual-key-here

# 重新运行
python UNIFIED_MAIN.py
```

#### ❌ 如果遇到 "No module named 'xxx'" 错误
1. 检查是否在正确的目录
2. 确认Python路径设置
3. 使用 `pip list` 查看已安装的包

#### ❌ 如果遇到 LangChain 版本问题
```bash
# 升级到最新版本
pip install -U langchain langchain-core langchain-openai

# 或者使用兼容版本
pip install "langchain>=1.0.0,<2.0.0"
```

---

## 🎯 推荐的启动流程

1. **复制模板**: `cp .env.template .env`
2. **编辑.env文件**: 添加你的实际API密钥
3. **运行统一版本**: `python UNIFIED_MAIN.py`
4. **享受对话**: 输入你的问题，开始使用AI Agent！

---

## 📝 文件说明

- `UNIFIED_MAIN.py` - 新的统一启动脚本，处理所有版本问题
- `.env.template` - 环境变量模板文件
- `main.py` - 原始复杂版本，需要手动修复
- `simple_main.py` - 极简版本，仅用于测试

---

**现在就开始使用吧！** 🚀