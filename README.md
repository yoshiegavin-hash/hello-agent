# Hello Agent 项目文档

## 一、项目概述

本项目是一个基于 ReAct（Reason + Act）模式的智能旅行助手 Agent，能够根据用户需求查询天气并推荐景点。

## 二、项目结构

```
hello-agent/
├── main.py                  # 入口文件
├── config.py                # 环境配置加载
├── prompts.py               # 系统提示词
├── llm_client.py            # LLM API 客户端
├── runner.py                # 主运行循环
├── .env                     # 环境变量配置
├── tools/
│   ├── __init__.py          # 工具注册表
│   ├── weather_tool.py      # 天气查询工具
│   └── attraction_tool.py   # 景点搜索工具
└── agent/
    ├── __init__.py          # Agent 模块入口
    ├── assistant.py         # TravelAssistant 助手类
    ├── parser.py            # 动作解析器
    └── display.py           # 对话历史格式化输出
```

## 三、模块说明

| 模块 | 职责 |
|---|---|
| `config.py` | 加载 `.env` 文件，读取 API 密钥、BASE_URL、模型名称等配置 |
| `prompts.py` | 定义 Agent 的系统提示词，规定 Thought-Action 输出格式 |
| `tools/weather_tool.py` | 调用 wttr.in API 查询城市实时天气 |
| `tools/attraction_tool.py` | 调用 Tavily Search API 搜索景点推荐 |
| `tools/__init__.py` | 统一注册所有可用工具到 `available_tools` 字典 |
| `llm_client.py` | 封装 OpenAI SDK，调用兼容 OpenAI 接口的 LLM 服务 |
| `agent/assistant.py` | `TravelAssistant` 类，管理对话历史、调用 LLM |
| `agent/parser.py` | `parse_action()` 函数，解析 LLM 输出的工具调用或 Finish 指令 |
| `agent/display.py` | `display_conversation()` 函数，美化打印对话历史 |
| `runner.py` | `run_assistant()` 主循环：Prompt → LLM → Parse → Tool → Observation |

## 四、核心运行逻辑

Agent 运行基于 ReAct 模式（Reason + Act），流程如下：

```
用户输入
  ↓
构建完整 Prompt（系统提示词 + 对话历史）
  ↓
调用 LLM 生成 Thought + Action
  ↓
解析 Action
  ├── 是工具调用 → 执行工具 → 获取 Observation → 加入历史 → 继续循环
  └── 是 Finish → 提取最终答案 → 返回结果
```

具体步骤：

1. **初始化**：创建 `TravelAssistant`，添加用户输入到对话历史
2. **循环迭代**（默认最多 5 次）：
   - 将对话历史拼接为完整 Prompt，调用 LLM
   - 截断多余的 Thought-Action 对，只保留第一个
   - 解析 `Action:` 后的内容
   - 如果是 `Finish[...]`，提取答案并返回
   - 如果是 `tool_name(args)`，从 `available_tools` 字典中找到对应函数并执行
   - 将执行结果作为 `Observation` 加入对话历史，进入下一轮
3. **超时处理**：达到最大循环次数仍未完成，返回超时提示

## 四.1 LLM 如何理解用户输入

本 Agent **不是**通过传统的 NLP 技术（如命名实体识别 NER、意图分类、正则提取）来提取地点等信息的，它的理解能力完全来自 LLM 自身的训练。

### 1. 系统提示词提供"工具清单"

在 `prompts.py` 中，系统提示词告诉 LLM：

```
可用工具:
- get_weather(city: str): 查询指定城市的实时天气
- get_attraction(city: str, weather: str): 根据城市和天气搜索景点
```

LLM 从这里知道了：我需要提取一个 `city` 参数传给 `get_weather`。

### 2. LLM 自身具备世界知识

当用户说 `"帮我查询一下今天北京的天气"`，LLM 凭借预训练时学到的语言理解能力，自然知道：

- "北京" = 城市名 → 对应 `city` 参数
- "天气" = 意图是查天气 → 应该调用 `get_weather`

这不是代码逻辑判断的，而是 LLM 本身的语义理解。它在训练时见过无数类似句子，知道"北京"是地点。

### 3. 输出格式约束引导 LLM 结构化输出

系统提示词要求 LLM 必须按格式输出：

```
Thought: [思考过程]
Action: get_weather(city="北京")
```

LLM 会把理解到的内容填充到这个模板中，生成正确的函数调用字符串。

### 4. 代码只负责解析这个字符串

`runner.py` 中的 `parse_action()` 用正则表达式从 LLM 的输出中提取函数名和参数：

```python
# 从 'get_weather(city="北京")' 中提取出:
# tool_name = "get_weather"
# kwargs = {"city": "北京"}
```

### 关键总结

| 角色 | 负责什么 |
|---|---|
| **LLM** | 理解自然语言、识别实体（地点/时间等）、选择正确的工具 |
| **提示词** | 告诉 LLM 有哪些工具、参数名是什么、输出格式是什么 |
| **代码** | 只负责调用 LLM、解析字符串、执行对应的 Python 函数 |

这就是 **ReAct 模式** 的核心思想：让大模型负责思考和决策，代码只负责执行和反馈。

## 五、遇到的问题与解决方案

### 问题 1：代码结构混乱

**问题描述**：原始代码全部写在一个 `FirstAgentTest.py` 文件中，包含配置、提示词、工具定义、LLM 客户端、助手类、解析函数、展示函数和运行逻辑，难以维护和扩展。

**解决方案**：将代码按职责拆分为多个模块文件（见上方项目结构），每个文件只关注单一功能。

---

### 问题 2：Windows GBK 编码错误

**问题描述**：运行 `python main.py` 时报错 `UnicodeEncodeError: 'gbk' codec can't encode character '\u2705'`。Windows 控制台默认 GBK 编码，无法打印 emoji 字符。

**解决方案**：将所有文件中的 emoji 打印（如 `✅`）替换为纯 ASCII 文本（如 `[OK]`）。

---

### 问题 3：TAVILY_API_KEY 为 None 导致启动崩溃

**问题描述**：运行时报错 `TypeError: str expected, not NoneType`。原因是 `.env` 文件中未配置 `TAVILY_API_KEY`，导致 `os.getenv()` 返回 `None`，而 `os.environ['TAVILY_API_KEY'] = None` 不接受 `None` 值。

**解决方案**：
- 在 `config.py` 中添加空值判断：`if TAVILY_API_KEY: os.environ['TAVILY_API_KEY'] = TAVILY_API_KEY`
- 创建 `.env` 文件模板，提示用户填入真实的 API Key

---

### 问题 4：LLM API 返回 404 错误

**问题描述**：调用 LLM 时返回 `Error code: 404`，所有循环都失败。

**原因分析**：
- `llm_client.py` 使用的是 OpenAI SDK
- `.env` 中的 `BASE_URL` 配置为 `https://dashscope.aliyuncs.com/apps/anthropic`，这是 Anthropic 兼容端点
- OpenAI SDK 需要 OpenAI 兼容端点，正确路径为 `https://dashscope.aliyuncs.com/compatible-mode/v1`

**解决方案**：将 `.env` 中的 `ANTHROPIC_BASE_URL` 改为正确的 OpenAI 兼容端点：
```
ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
```

---

### 问题 5：环境变量缓存未更新

**问题描述**：修改 `.env` 文件后运行程序，仍然使用旧的环境变量值，导致 404 错误持续。

**解决方案**：在 `config.py` 中将 `load_dotenv()` 改为 `load_dotenv(override=True)`，强制覆盖已存在的环境变量。

## 六、环境配置

在 `.env` 文件中配置以下参数：

```env
ANTHROPIC_API_KEY=your_api_key_here
ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
ANTHROPIC_MODEL=qwen3.6-plus
TAVILY_API_KEY=your_tavily_key_here
```

## 七、运行方式

```bash
python main.py
```
