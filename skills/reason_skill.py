import os
import logging
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)

reason_skill_spec = {
    "name": "reasoned_answer",
    "description": "根据用户的原始查询和 Milvus 检索到的已知信息，按推理流程生成最终回答",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "用户的原始查询"
            },
            "context": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Milvus 检索+分类后的已知信息列表"
            }
        },
        "required": ["query", "context"]
    }
}

_REASON_TEMPLATE = """
背景：人员信息已经录入数据库，用户询问员工在岗情况，公司配备了无线感知的设备，能获取无线信号存入了数据库。
当用户提问，检索系统会到数据库检索当时的无线信号，将其发送到数据库中比对，比对的结果在已知信息中，你的任务是依靠已知信息回答问题。
1.理解问题后，关注已知信息中的内容，分析与问题相关的情境。
2.根据信息和问题情境，回答查询中的问题。
示例：
问题："早上10点李四在办公室吗"
已知信息："张三"
代表从当时的无线信号匹配结果是：假如李四的工位是3号，在那个时刻张三在李四的位置，员工不匹配，则意味着李四不在。
回答：李四不在办公室

start：
问题：{query}
已知信息：{context}
请直接输出"回答：",不要有其他内容。
"""


def reasoned_answer(query: str, context: list) -> str:
    """根据原始查询和已知信息，生成最终推理回答。

    Args:
        query: 用户的原始查询字符串。
        context: Milvus 检索+分类后的已知信息列表。

    Returns:
        最终回答字符串。失败时返回错误提示。
    """
    try:
        if not context or all(c == "" for c in context):
            return "抱歉，我没有找到相关信息。请尝试换一种方式提问。"

        context_str = "; ".join([c for c in context if c])
        prompt = _REASON_TEMPLATE.format(query=query, context=context_str)
        logger.info(f"推理提示: {prompt}")

        llm = ChatOpenAI(
            model=os.getenv('OLLAMA_MODEL', 'qwen3.5:2b'),
            base_url=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1'),
            api_key='ollama'
        )

        answer = llm.invoke(prompt)
        full_content = answer.content
        logger.info(f"LLM原始回答: {full_content}")

        if "回答：" in full_content:
            return full_content.split("回答：")[-1].strip()
        return full_content.strip()

    except Exception as e:
        logger.error(f"reasoned_answer 执行失败: {e}")
        return "抱歉，处理您的查询时出现了问题。请稍后再试。"
