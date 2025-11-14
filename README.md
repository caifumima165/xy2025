# XY2025 - Terminal LLM Tool

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

一个类似 Claude Code 的终端命令行工具，可以连接多种大语言模型 API，提供优雅的交互式聊天体验。

## ✨ 特性

- 🔌 **多 LLM 支持**：支持 OpenAI、Anthropic Claude、Ollama（本地模型）等多种 LLM 提供商
- 💬 **交互式对话**：流式输出，实时响应，体验流畅
- 📝 **会话管理**：自动保存对话历史，可随时恢复之前的会话
- ⚙️ **灵活配置**：支持多个 API 配置，轻松切换不同模型
- 🎨 **美观界面**：基于 Rich 库的彩色终端界面，支持 Markdown 渲染
- 🚀 **易于扩展**：模块化设计，轻松添加新的 LLM 提供商

## 📦 安装

### 从源码安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/xy2025.git
cd xy2025

# 安装依赖
pip install -e .
```

### 使用 pip 安装（开发模式）

```bash
pip install -e .
```

## 🚀 快速开始

### 1. 配置 API 密钥

首次运行时，工具会自动创建默认配置文件。你需要配置 API 密钥：

```bash
# 方式 1: 使用环境变量
export OPENAI_API_KEY="your-openai-api-key"
export ANTHROPIC_API_KEY="your-anthropic-api-key"

# 方式 2: 创建 .env 文件
echo "OPENAI_API_KEY=your-openai-api-key" > .env
echo "ANTHROPIC_API_KEY=your-anthropic-api-key" >> .env
```

### 2. 启动聊天

```bash
# 使用默认提供商开始聊天
xy chat

# 使用指定提供商
xy chat --provider anthropic

# 恢复之前的会话
xy chat --session 20240115_143022
```

### 3. 交互命令

在聊天界面中，可以使用以下命令：

- `/help` - 显示帮助信息
- `/clear` - 清除对话历史
- `/save` - 手动保存当前会话
- `/exit` 或 `/quit` 或 `/q` - 退出程序

## 📚 使用指南

### 管理提供商

#### 列出所有提供商

```bash
xy list-providers
```

#### 添加新提供商

```bash
xy add-provider \
  --name my-gpt4 \
  --type openai \
  --model gpt-4-turbo-preview \
  --api-key YOUR_API_KEY \
  --temperature 0.7
```

#### 设置默认提供商

```bash
xy set-default my-gpt4
```

### 会话管理

#### 列出所有会话

```bash
xy list-sessions
```

#### 删除会话

```bash
xy delete-session 20240115_143022
```

### 查看配置

```bash
# 显示配置文件路径
xy config-path
```

## ⚙️ 配置文件

配置文件位于 `~/.xy2025/config.json`，示例：

```json
{
  "default_provider": "openai",
  "providers": {
    "openai": {
      "provider_type": "openai",
      "api_key": "sk-...",
      "model": "gpt-4",
      "temperature": 0.7,
      "max_tokens": 2000
    },
    "anthropic": {
      "provider_type": "anthropic",
      "api_key": "sk-ant-...",
      "model": "claude-3-5-sonnet-20241022",
      "temperature": 0.7,
      "max_tokens": 4096
    },
    "ollama": {
      "provider_type": "ollama",
      "base_url": "http://localhost:11434",
      "model": "llama2",
      "temperature": 0.7
    }
  },
  "session_dir": "/home/user/.xy2025/sessions"
}
```

## 🔧 支持的提供商

### OpenAI

```bash
xy add-provider \
  --name openai \
  --type openai \
  --model gpt-4 \
  --api-key YOUR_OPENAI_API_KEY
```

支持的模型：
- `gpt-4`
- `gpt-4-turbo-preview`
- `gpt-3.5-turbo`

### Anthropic Claude

```bash
xy add-provider \
  --name anthropic \
  --type anthropic \
  --model claude-3-5-sonnet-20241022 \
  --api-key YOUR_ANTHROPIC_API_KEY
```

支持的模型：
- `claude-3-5-sonnet-20241022`
- `claude-3-opus-20240229`
- `claude-3-sonnet-20240229`
- `claude-3-haiku-20240307`

### Ollama（本地模型）

首先安装并运行 [Ollama](https://ollama.ai/)：

```bash
# 安装 Ollama
curl https://ollama.ai/install.sh | sh

# 拉取模型
ollama pull llama2

# 添加到 xy2025
xy add-provider \
  --name ollama \
  --type ollama \
  --model llama2 \
  --base-url http://localhost:11434
```

支持的模型：
- `llama2`
- `mistral`
- `codellama`
- 等其他 Ollama 支持的模型

## 🏗️ 项目结构

```
xy2025/
├── xy2025/
│   ├── __init__.py           # 包初始化
│   ├── cli.py                # CLI 入口和交互界面
│   ├── config.py             # 配置管理
│   ├── session.py            # 会话管理
│   ├── utils.py              # 工具函数
│   └── providers/            # LLM 提供商
│       ├── __init__.py
│       ├── base.py           # 基类
│       ├── openai_provider.py
│       ├── anthropic_provider.py
│       └── ollama_provider.py
├── requirements.txt          # 依赖列表
├── setup.py                  # 安装配置
└── README.md                 # 项目文档
```

## 🔌 扩展支持

要添加新的 LLM 提供商，只需：

1. 在 `xy2025/providers/` 目录下创建新的提供商文件
2. 继承 `BaseLLMProvider` 类
3. 实现 `chat()` 和 `get_model_name()` 方法
4. 在 `utils.py` 中注册新提供商

示例：

```python
from typing import List, Generator, Dict, Any
from .base import BaseLLMProvider, Message

class CustomProvider(BaseLLMProvider):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # 初始化你的 API 客户端

    def chat(self, messages: List[Message], stream: bool = True) -> Generator[str, None, None]:
        # 实现聊天逻辑
        pass

    def get_model_name(self) -> str:
        return self.model
```

## 📝 示例

### 基本对话

```bash
$ xy chat

╭─────────────────────────────────────────╮
│ XY2025 Terminal LLM Tool                │
│                                         │
│ Provider: openai                        │
│ Model: gpt-4                            │
│ Session: 20240115_143022                │
╰─────────────────────────────────────────╯

You: 你好，请介绍一下自己