# ChatLLM • 小学究

**ChatLLM • 小学究** 是一个基于 [ChatLLM.cpp](https://github.com/foldl/chatllm.cpp)
的个性化编程学习助手，通过 AI 驱动的方式为小学生提供个性化的编程教育体验。系统能够：

- 根据个人情况制定大约 15 节课的学习计划
- 互动式的编程讲义和练习题
- 习题讲解与答疑
- 追踪学习进度并提供复习功能

## 功能特性

* 🎯 个性化学习计划
    - 支持多种编程语言学习（Python、C++、Java、JavaScript 等）
    - 根据学生基本信息自动生成定制化的课程

* 🔐 完全本地运行
    - 保护隐私
    - 默认使用 Qwen3-Coder 稀疏模型，可纯 CPU 运行

* 📚 智能教学内容
    - AI 生成的 Markdown 格式讲义
    - 自动出题系统，生成选择题练习
    - 解题讲解和答疑

* 💬 互动式学习体验
    - 一对一问答系统
    - 庆祝动画和激励机制

## 系统要求

- Python 3.10+
- Streamlit
- ChatLLM 库
- 支持的操作系统：Windows、macOS、Linux

## 安装步骤

1. 克隆项目到本地：
```bash
git clone <repository-url>
cd qwen-academia
```

2. 安装依赖：
```bash
pip install -r requirements.txt
# 安装 ChatLLM 库（请参考 ChatLLM 文档）
```

3. 确保 `src/` 目录下包含必要的 ChatLLM 动态库文件

## 使用方法

### 基本启动

```bash
# 使用默认配置启动
streamlit run src/main.py

# 指定状态文件位置
streamlit run src/main.py -- data/my_state.json

# 指定模型和状态文件
streamlit run src/main.py -- data/my_state.json :qwen3-coder

# 指定模型和状态文件，设置/修改 ChatLLM 启动参数 (.... 可以是 ChatLLM 支持的任意参数)
streamlit run src/main.py -- data/my_state.json :qwen3-coder ....
```

状态文件里包含了学习内容、学习进度等所有信息。

模型还可通过环境变量 `CHATLLM_ACADEMIA_MODEL` 设置（即可以指定模型 ID，也可以指定完整文件名）：

```bash
# Windows
set CHATLLM_ACADEMIA_MODEL=/path/to/model/file or model_id

# macOS/Linux
export CHATLLM_ACADEMIA_MODEL=/path/to/model/file or model_id
```

模型指定的优先级：命令行参数 > 环境变量 > 内置默认值。内置默认值为 `:qwen3-coder`，即 [Qwen3 Coder 模型](https://github.com/QwenLM/Qwen3-Coder)。

### 学习流程

```mermaid
flowchart TD
    A[开始] --> B[个人信息录入]
    B --> |填写基本信息和学习目标| C[生成学习计划]
    C --> |AI制定15节课方案| D[开始第一课]

    D --> E[学习课程内容]
    E --> |阅读讲义| F[完成练习题]
    F --> |选择题练习| G{是否有疑问?}

    G --> |有问题| H[问答互动]
    H --> |解答疑问| I{本课是否完成?}
    G --> |没问题| I

    I --> |未完成| E
    I --> |完成| J{是否还有下一课?}

    J --> |有| K[进入下一课]
    K --> E
    J --> |没有| L[课程完成]

    L --> M[个性化总结]
    M --> N[复习系统]
    N --> |随时回顾任意课程| O[结束]

    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style H fill:#fff3e0
    style L fill:#e8f5e8
    style O fill:#ffebee
```

## 项目结构

```
qwen-academia/
├── README.md               # 项目说明文档
└── src/                    # 源代码目录
    ├── main.py             # 主程序入口
    ├── chatllm.py          # ChatLLM 接口封装
    ├── binding.py          # Python 绑定
    ├── model_downloader.py # 模型下载器
    ├── models.json         # 模型配置
    └── *.dll/*.so          # ChatLLM.cpp 动态库文件
```

## 配置说明

### 状态文件格式

学习进度保存在 JSON 格式的状态文件中，包含以下主要字段：

- `profile`: 学生自我介绍
- `basic_info`: 提取的基本信息（姓名、语言、目标）
- `plan`: 15节课的学习计划
- `content`: 每节课的讲义内容
- `excises`: 每节课的练习题
- `progress`: 学习进度追踪
- `current_lesson`: 当前课程编号

### ChatLLM.cpp 参数配置

默认使用以下参数：
- `--max-length 8000`: 上下文最大长度
- `--batch-size 400`: 批处理大小
- `-ngl all`: 使用 GPU
- `-m <model>`: 指定模型

## 贡献指南

欢迎提交 Issue 和 Pull Request 来改进项目！

## 局限

本程序只能在一个页面中使用。