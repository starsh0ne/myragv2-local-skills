import os
import logging
from functools import lru_cache

from sentence_transformers import SentenceTransformer
from pymilvus import connections, Collection
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)

vector_skill_spec = {
    "name": "search_and_classify",
    "description": "对查询列表进行向量编码 → Milvus 语义检索 → LLM 上下文分类，返回每个查询对应的分类结果",
    "parameters": {
        "type": "object",
        "properties": {
            "query_list": {
                "type": "array",
                "items": {"type": "string"},
                "description": "待检索的查询词列表，如 ['张三', '李四']"
            }
        },
        "required": ["query_list"]
    }
}


@lru_cache(maxsize=1)
def _load_embedding_model():
    """延迟加载 embedding 模型（单例，只加载一次）。"""
    model_path = os.getenv(
        'EMBEDDINGS_MODEL_PATH',
        r'D:\code\rag-retrieval-main\embeding\bge-large-zh-v1.5\BAAI\bge-large-zh-v1___5'
    )
    logger.info(f"加载 Embedding 模型: {model_path}")
    return SentenceTransformer(model_path, device="cuda")


def _connect_to_milvus() -> bool:
    """连接到 Milvus 数据库。"""
    try:
        connections.connect(
            alias="default",
            host=os.getenv('MILVUS_HOST', 'localhost'),
            port=os.getenv('MILVUS_PORT', '19530')
        )
        logger.info("成功连接至 Milvus")
        return True
    except Exception as e:
        logger.error(f"连接 Milvus 失败: {e}")
        return False


def _search_collection(collection, query_vector, limit=1):
    """在 Milvus 集合中执行向量相似度搜索。"""
    search_params = {
        "metric_type": "L2",
        "params": {"nprobe": 10}
    }
    return collection.search(
        data=query_vector,
        anns_field="vectors",
        param=search_params,
        limit=limit,
        output_fields=["metadata"]
    )


_CLASSIFY_TEMPLATE = """你是一个数据分类助手，利用上下文的已分类数据，只关注上下文中'input'和'output'的内容，对用户输入的未分类数据进行分类，只需要将'output'的内容作为回答即可，不能有多余的请求和回答。
上下文:{context}
用户输入:{user_input}
answer:
"""


def _classify_with_llm(retriever_str: str, user_input: str) -> str:
    """用 LLM 对检索结果进行分类，返回分类结果字符串。"""
    prompt = _CLASSIFY_TEMPLATE.format(context=retriever_str, user_input=user_input)

    llm = ChatOpenAI(
        model=os.getenv('OLLAMA_MODEL', 'qwen3.5:2b'),
        base_url=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1'),
        api_key='ollama'
    )
    answer = llm.invoke(prompt)
    logger.info(f"分类结果: {answer.content}")
    return answer.content


def search_and_classify(query_list: list) -> list:
    """对查询列表执行：向量编码 → Milvus 检索 → LLM 分类。

    Args:
        query_list: 待检索的查询词列表。

    Returns:
        每个查询对应的 LLM 分类结果列表。
    """
    try:
        model = _load_embedding_model()

        if not _connect_to_milvus():
            return []

        collection_name = "class_name_data"
        collection = Collection(collection_name)

        if isinstance(query_list, str):
            query_list = [query_list]

        context = []
        for query in query_list:
            if not query:
                context.append("")
                continue

            query_vector = [model.encode(str(query)).tolist()]
            retriever = _search_collection(collection, query_vector)

            if not retriever:
                context.append("")
                continue

            retriever_str = str(retriever)
            logger.info(f"检索结果: {retriever_str[:200]}...")

            try:
                classified = _classify_with_llm(retriever_str, query)
                context.append(classified)
            except Exception as e:
                logger.error(f"LLM 分类失败: {e}")
                context.append("")

        return context

    except Exception as e:
        logger.error(f"search_and_classify 执行失败: {e}")
        return []
