# 智能问答系统 v2 - Skill 架构版 (RAG-based Q&A)

基于 **检索增强生成 (RAG)** 的智能问答系统，利用 WiFi 信道状态信息（CSI）数据进行人员定位与查询。系统通过 **Dify 工作流** 解析自然语言查询，结合 **Milvus 向量数据库** 进行语义检索，最终由 **本地 LLM (Ollama)** 生成回答。

## 系统架构

```
用户查询 → Dify 工作流 (查询分解) → Milvus (向量检索) → LLM 分类 → LLM 推理 (最终回答)
               ↓                          ↓                   ↓               ↓
         [dify_skill]             [vector_skill]               [reason_skill]
```

所有业务逻辑封装为独立 **Skill 模块**，每个 Skill 可单独调用、测试，且可直接注册为 AI 模型的 Tool Calling 接口。

## 项目结构

```
├── app.py                        # Flask Web 服务入口
├── skills/                       # Skill 模块（核心业务逻辑）
│   ├── __init__.py               # Skill 注册中心
│   ├── dify_skill.py             # Skill 1: Dify 工作流查询
│   ├── vector_skill.py           # Skill 2: 向量检索 + LLM 语义分类
│   └── reason_skill.py           # Skill 3: 推理回答
├── static/                       # Web 静态文件
├── templates/                    # HTML 模板
├── data/                         # CSI 特征数据集
├── pic/                          # 架构图
├── test/                         # 测试脚本
│   ├── full_workflow_test.py     # 完整流程测试
│   ├── query_milvus_test.py      # 向量检索测试
│   ├── dify_test.py              # Dify API 测试
│   └── ...
├── .env.example                  # 环境变量模板
└── requirements.txt              # Python 依赖
```

## Skill 模块说明

| Skill | 函数 | 功能 | 可注册为 Tool |
|---|---|---|---|
| `dify_skill` | `dify_query(query)` | 通过 Dify 工作流解析自然语言查询，提取结构化身份列表 | ✅ |
| `vector_skill` | `search_and_classify(query_list)` | 向量编码 → Milvus 检索 → LLM 上下文分类 | ✅ |
| `reason_skill` | `reasoned_answer(query, context)` | 根据已知信息按推理流程生成最终回答 | ✅ |

每个 Skill 均导出 `*_skill_spec` 字典，可直接作为 LLM Function Calling 的 schema。

## 环境要求

- Python 3.10+
- [Milvus 向量数据库](https://milvus.io/)（推荐 Docker 部署）
- [Ollama](https://ollama.com/)（本地 LLM）
- Dify 工作流服务（可选，用于查询分解）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件：

| 变量 | 说明 | 示例 |
|---|---|---|
| `DIFY_API_KEY` | Dify 工作流 API 密钥 | `app-xxx` |
| `DIFY_BASE_URL` | Dify 服务地址 | `http://localhost:48080` |
| `DIFY_WORKFLOW_ID` | Dify 工作流 ID | `efa72100-...` |
| `OLLAMA_BASE_URL` | Ollama 服务地址 | `http://localhost:11434/v1` |
| `OLLAMA_MODEL` | Ollama 模型名称 | `llama3.1:70b` 或 `qwen3.5:2b` |
| `MILVUS_HOST` | Milvus 主机 | `localhost` |
| `MILVUS_PORT` | Milvus 端口 | `19530` |
| `EMBEDDINGS_MODEL_PATH` | BGE 嵌入模型路径 | `/path/to/bge-large-zh-v1.5` |

### 3. 启动服务

```bash
# Web 服务模式（默认端口 5000）
python app.py --mode server --port 5000

# 命令行交互模式
python app.py --mode cli
```

打开浏览器访问 `http://localhost:5000` 进入 Web 交互界面。

### 4. 运行测试

```bash
python test/full_workflow_test.py
```

## Skill 架构设计

每个 Skill 遵循统一的设计模式：

```python
# 1. 函数签名 — 清晰的输入输出
def dify_query(query: str) -> list: ...

# 2. Tool Calling Schema — 可直接注册给 LLM
dify_skill_spec = {
    "name": "dify_query",
    "description": "通过 Dify 工作流解析自然语言查询...",
    "parameters": { ... }
}

# 3. 内部实现 — 依赖注入、错误处理、日志
```

这种设计使得：
- **独立测试**：每个 Skill 可单独运行验证
- **模型集成**：将 `SKILL_SPECS` 注册到 LLM 即获得 Tool Calling 能力
- **灵活编排**：主流程 `chat()` 只是按顺序调用 Skills，可随时替换

## 许可证

本项目采用 [MIT License](LICENSE)。
