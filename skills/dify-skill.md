---
name: dify-skill
description: "通过 Dify 工作流 API 解析自然语言查询，返回结构化身份/名称列表"
---

# dify-skill

通过 Dify 工作流 API 解析自然语言查询，从用户提问中提取结构化的人员身份或名称列表。

## 接口

```
dify_query(query: str) → list[str]
```

## 输入

| 参数 | 类型 | 说明 |
|---|---|---|
| `query` | `string` | 用户的自然语言查询，例如 `"2025/03/20/10:00 赵六在不在实验室"` |

## 输出

- **成功**: `list[str]` — 从 Dify 工作流输出中提取的身份/查询词列表
- **降级**: `[query]` — 当环境变量缺失、API 失败、或工作流返回空结果时，将原始查询作为降级返回

## 依赖的环境变量

| 变量 | 说明 |
|---|---|
| `DIFY_API_KEY` | Dify 工作流 API 密钥 |
| `DIFY_BASE_URL` | Dify 服务地址，默认 `http://localhost:48080` |
| `DIFY_WORKFLOW_ID` | Dify 工作流 ID |

## 调用方式

作为独立函数调用，或注册为 LLM Tool Calling 的 tool。

## 约束

- Dify 工作流必须已发布且可访问
- 工作流输出格式预期为 `outputs.json[].records[].{identity_list|name}`
- 超时时间 120 秒
