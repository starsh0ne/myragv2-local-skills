import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from dotenv import load_dotenv

from skills import dify_query, search_and_classify, reasoned_answer

load_dotenv()


def chat(query):
    query_list = dify_query(query)
    context = search_and_classify(query_list)
    answer = reasoned_answer(query, context)
    return answer


def main():
    import time
    query = "2025/03/20/10:00 赵六在不在实验室"

    print("[1] Dify API ...", flush=True)
    t0 = time.time()
    try:
        query_list = dify_query(query)
        print(f"  -> Dify 返回: {query_list} ({time.time()-t0:.1f}s)", flush=True)
    except Exception as e:
        print(f"  -> Dify 失败: {e}", flush=True)
        return

    print("[2] Milvus + LLM ...", flush=True)
    t0 = time.time()
    try:
        context = search_and_classify(query_list)
        print(context)
        print(f"  -> Milvus 完成 ({time.time()-t0:.1f}s)", flush=True)
    except Exception as e:
        print(f"  -> Milvus 失败: {e}", flush=True)
        return

    print("[3] 最终 LLM ...", flush=True)
    t0 = time.time()
    try:
        answer = reasoned_answer(query, context)
        print(f"  -> 回答: {answer} ({time.time()-t0:.1f}s)", flush=True)
    except Exception as e:
        print(f"  -> 最终 LLM 失败: {e}", flush=True)


if __name__ == "__main__":
    main()
