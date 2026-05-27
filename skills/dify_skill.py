import os
import json
import requests
import logging

logger = logging.getLogger(__name__)

dify_skill_spec = {
    "name": "dify_query",
    "description": "通过 Dify 工作流解析自然语言查询，从查询中提取结构化的人员身份/名称列表",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "用户的自然语言查询，例如'2025/03/20/10:00 赵六在不在实验室'"
            }
        },
        "required": ["query"]
    }
}


def dify_query(query: str) -> list:
    """通过 Dify 工作流 API 解析查询，返回结构化身份列表。

    Args:
        query: 自然语言查询字符串。

    Returns:
        从工作流输出中提取的身份/查询词列表。失败时返回 [query] 作为降级。
    """
    try:
        api_key = os.getenv('DIFY_API_KEY')
        base_url = os.getenv('DIFY_BASE_URL', 'http://localhost:48080')
        workflow_id = os.getenv('DIFY_WORKFLOW_ID')

        if not workflow_id:
            logger.error("环境变量 DIFY_WORKFLOW_ID 未设置")
            return [query]

        api_url = f'{base_url}/v1/workflows/{workflow_id}/run'
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        body = {
            "inputs": {"prompt": query},
            "response_mode": "blocking",
            "user": "user-123"
        }

        logger.info(f"发送到Dify的查询: {query}")
        response = requests.post(api_url, headers=headers, json=body, timeout=120)
        response.raise_for_status()

        result = response.json()
        logger.info(f"Dify响应: {json.dumps(result, ensure_ascii=False)[:500]}")

        data = result.get('data', result)
        if data.get('status') != 'succeeded':
            logger.error(f"Dify工作流执行失败: {data.get('error', '未知错误')}")
            return [query]

        outputs = data.get('outputs', {})
        if isinstance(outputs, str):
            outputs = json.loads(outputs)

        records_json = outputs.get('json')
        if not records_json:
            logger.error("Dify工作流输出中未找到 'json' 字段")
            return [query]

        if isinstance(records_json, str):
            records_json = json.loads(records_json)

        query_list = []
        for group in records_json:
            for record in group.get('records', []):
                identity = record.get('identity_list') or record.get('name')
                if identity and identity not in query_list:
                    query_list.append(identity)

        if not query_list:
            logger.warning("Dify工作流输出中未找到身份字段，使用原始查询降级")
            return [query]

        logger.info(f"Dify处理后的查询列表: {query_list}")
        return query_list

    except Exception as e:
        logger.error(f"dify_query 执行失败: {e}")
        return [query]
