---
name: vector-skill
description: "对查询列表执行 向量编码 → Milvus 语义检索 → LLM 上下文分类"
---

# vector-skill

对查询列表依次执行：加载 SentenceTransformer 编码为向量 → Milvus 向量相似度搜索 → 使用 LLM 对检索结果进行分类，返回每个查询对应的分类结果。

## 接口

```
search_and_classify(query_list: list[str]) → list[str]
```

## 输入

| 参数 | 类型 | 说明 |
|---|---|---|
| `query_list` | `array[string]` | 待检索的查询词列表，如 `["张三", "李四"]` |

## 输出

- **成功**: `list[str]` — 每个查询对应的 LLM 分类结果列表（与输入顺序一致）
- **失败**: `[]` — 连接 Milvus 失败或执行异常时返回空列表

## 内部流程

```
query → SentenceTransformer 编码 → Milvus search(L2, limit=1)
      → LLM 分类 prompt → 分类结果
```

LLM 分类使用以下提示模板，只关注检索结果中的 `input/output` 字段，输出 `output` 的值。

## 依赖的环境变量

| 变量 | 说明 |
|---|---|
| `EMBEDDINGS_MODEL_PATH` | BGE 嵌入模型路径 |
| `MILVUS_HOST` | Milvus 主机，默认 `localhost` |
| `MILVUS_PORT` | Milvus 端口，默认 `19530` |
| `OLLAMA_BASE_URL` | Ollama 服务地址，默认 `http://localhost:11434/v1` |
| `OLLAMA_MODEL` | 分类 LLM 模型名，默认 `qwen3.5:2b` |

## 约束

- embedding 模型使用 `lru_cache` 单例加载，仅初始化一次
- 需要 CUDA 环境（模型默认加载到 `cuda`）
- Milvus 集合名固定为 `class_name_data`，向量字段名 `vectors`
- Milvus 必须预先启动并可连接
