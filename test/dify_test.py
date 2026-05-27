import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()


def test_dify_api():
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://localhost:48080')
    workflow_id="efa72100-ded8-4115-aa3b-a8b4aa91ac10"#d0f199ac-8472-4443-b98c-352abe40bc58,d3faf789-08f5-4139-b91c-a4a445738790
    app_id="d3faf789-08f5-4139-b91c-a4a445738790"
    api_url = f'{base_url}/v1/workflows/{workflow_id}/run'
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    body = {
        "inputs": {
            "prompt": "2025/03/20/10:00 赵六在不在实验室"
        },
        "response_mode": "blocking",
        "user": "test-user"
    }

    print("=" * 60)
    print("Dify 工作流 API 连通性测试")
    print("=" * 60)
    print(f"\n请求 URL: {api_url}")
    print(f"请求头: {json.dumps(headers, indent=2)}")
    print(f"请求体: {json.dumps(body, ensure_ascii=False, indent=2)}")

    try:
        response = requests.post(api_url, headers=headers, json=body, timeout=60)
        print(f"\n{'=' * 60}")
        print(f"响应状态码: {response.status_code}")
        print(f"{'=' * 60}")

        if response.status_code == 200:
            result = response.json()
            print(f"\n完整响应:")
            print(json.dumps(result, ensure_ascii=False, indent=2))

            # 解析输出内容
            data = result.get('data', result)
            print(f"\n{'=' * 60}")
            print("解析结果")
            print(f"{'=' * 60}")
            print(f"工作流状态: {data.get('status')}")

            if data.get('status') == 'succeeded':
                outputs = data.get('outputs', {})
                if isinstance(outputs, str):
                    outputs = json.loads(outputs)

                # Dify 工作流输出格式：outputs.json[].records[]
                records_json = outputs.get('json') or outputs.get('result') or outputs.get('text')
                if not records_json:
                    print(f"输出内容: {json.dumps(outputs, ensure_ascii=False)[:500]}")
                else:
                    print(f"\n解析记录:")
                    if isinstance(records_json, str):
                        records_json = json.loads(records_json)

                    for group in records_json:
                        for record in group.get('records', []):
                            print(f"  - 姓名: {record.get('name', 'N/A')}")
                            print(f"    区域: {record.get('area', 'N/A')}")
                            print(f"    房间: {record.get('room', 'N/A')}")
                            print(f"    时间: {record.get('time', 'N/A')}")
                            print(f"    工位: {record.get('work_location', 'N/A')}")
                            print()

                    # 提取查询列表（姓名列表）
                    query_list = []
                    for group in records_json:
                        for record in group.get('records', []):
                            name = record.get('name')
                            if name:
                                query_list.append(name)

                    if query_list:
                        print(f"提取的 Milvus 查询列表: {query_list}")
            else:
                print(f"错误信息: {data.get('error', '无')}")
        else:
            print(f"响应内容: {response.text}")

    except requests.exceptions.ConnectionError:
        print(f"\n[错误] 无法连接到 {base_url}，请确认 Dify 服务是否已启动")
    except requests.exceptions.Timeout:
        print(f"\n[错误] 请求超时，工作流执行可能耗时过长")
    except Exception as e:
        print(f"\n[错误] {e}")


if __name__ == "__main__":
    test_dify_api()
