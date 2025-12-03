# 基于LangGraph的自动化行业竞品分析智能体

## 项目简介

这是一个基于LangGraph 1.0构建的自动化竞品分析智能体，通过规划师、研究员、分析师三个角色化智能体的协作，实现端到端的竞品分析流程。

### 核心功能

- **多角色智能体协作**：规划师制定分析大纲，研究员执行搜索与总结，分析师合成最终报告
- **智能循环机制**：自动检查研究质量，信息不足时触发重新搜索
- **健壮的工具调用**：所有外部工具调用都有超时和重试机制
- **详细的Token统计**：记录每次分析的Token消耗情况
- **Markdown格式报告**：生成结构化的竞品分析报告

## 技术栈

- **LangGraph 1.0**：工作流编排框架
- **LangChain**：LLM调用和工具集成
- **OpenAI**：大语言模型
- **Tavily**：搜索引擎集成
- **Pydantic**：数据验证和状态管理
- **UV**：包管理器

## 项目结构

```
src/
├── agent/                # 核心代码目录
│   ├── __init__.py       # 包初始化
│   ├── states.py         # 状态定义
│   ├── tools.py          # 工具函数
│   ├── nodes.py          # 智能体节点
│   └── workflow.py       # 工作流编排
└── __init__.py
run_analysis.py           # 运行脚本
.env                      # 环境变量配置
pyproject.toml            # 项目配置和依赖
```

## 快速开始

### 1. 安装依赖

```bash
# 使用UV安装依赖
uv venv
uv sync
```

### 2. 配置环境变量

复制并编辑`.env`文件，添加必要的API密钥：

```
LANGSMITH_PROJECT=competitive_analysis_agent

# LLM Provider API Keys
LANGSMITH_API_KEY=
DASHSCOPE_API_KEY=
DASHSCOPE_BASE_URL=


# Search API
TAVILY_API_KEY=

# 项目配置
MAX_RETRIES=3
SEARCH_TIMEOUT=30
SCRAPE_TIMEOUT=45

# 日志级别
LOG_LEVEL=INFO
```

## API使用


## 工作流程

1. **规划阶段**：规划师根据用户需求制定详细的分析大纲
2. **研究阶段**：研究员根据大纲执行搜索，搜集相关信息
3. **检查阶段**：检查研究结果的质量和完整性
4. **分析阶段**：分析师对收集到的信息进行深入分析
5. **报告阶段**：生成最终的Markdown格式分析报告

## Graph
![img.png](static/img.png)

## 配置说明

在`.env`文件中，您可以配置以下参数：

- `OPENAI_API_KEY`: OpenAI API密钥
- `TAVILY_API_KEY`: Tavily搜索引擎API密钥
- `MAX_RETRIES`: 最大重试次数（默认3次）
- `SEARCH_TIMEOUT`: 搜索超时时间（默认30秒）
- `SCRAPE_TIMEOUT`: 网页抓取超时时间（默认45秒）
- `LOG_LEVEL`: 日志级别（默认INFO）

## 结果演示
在langgraph-cli中的可视化调试工具测试演示
### 1. 输入到规划节点执行
![img.png](static/img_0.png)
### 2. 进入研究节点
![img_1.png](static/img_1.png)
### 3. 进入检查节点
![img_2.png](static/img_2.png)
### 4. 进入总结报告节点
![img_3.png](static/img_3.png)
### 5. 输出结果，由于结果过多，只截图部分结果
![img_4.png](static/img_4.png)

![img_5.png](static/img_5.png)

![img_6.png](static/img_6.png)




