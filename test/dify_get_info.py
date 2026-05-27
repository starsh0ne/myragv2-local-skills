import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()


def get_all_apps():
    """获取所有应用列表"""
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://127.0.0.1')

    url = f"{base_url}/v1/apps"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    print("=" * 70)
    print("获取所有应用列表")
    print("=" * 70)
    print(f"URL: {url}")
    print(f"API Key: {api_key[:30]}..." if len(api_key) > 30 else f"API Key: {api_key}")
    print("-" * 70)

    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            apps = data.get('data', [])

            print(f"\n✅ 成功获取 {len(apps)} 个应用:\n")

            for i, app in enumerate(apps, 1):
                print(f"{i}. 应用名称: {app.get('name', 'N/A')}")
                print(f"   应用ID (App ID): {app.get('id', 'N/A')}")
                print(f"   应用类型: {app.get('mode', 'N/A')}")  # workflow, chat, completion
                print(f"   应用描述: {app.get('description', '无')}")
                print(f"   是否已发布: {app.get('is_published', False)}")
                print(f"   创建时间: {app.get('created_at', 'N/A')}")
                print(f"   更新时间: {app.get('updated_at', 'N/A')}")
                print("-" * 50)

            return apps
        else:
            print(f"❌ 获取失败: {response.text}")
            return None

    except Exception as e:
        print(f"❌ 异常: {e}")
        return None


def get_app_info(app_id):
    """获取指定应用的详细信息"""
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://127.0.0.1')

    url = f"{base_url}/v1/apps/{app_id}"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    print("=" * 70)
    print(f"获取应用详细信息 - App ID: {app_id}")
    print("=" * 70)
    print(f"URL: {url}")
    print("-" * 70)

    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            app = response.json()
            print(f"\n✅ 应用信息:")
            print(json.dumps(app, ensure_ascii=False, indent=2))

            print(f"\n关键信息:")
            print(f"  应用名称: {app.get('name')}")
            print(f"  应用ID: {app.get('id')}")
            print(f"  应用类型: {app.get('mode')}")
            print(f"  是否已发布: {app.get('is_published')}")

            # 如果有工作流信息
            if 'workflow' in app:
                workflow = app['workflow']
                print(f"\n  关联的工作流:")
                print(f"    工作流ID: {workflow.get('id')}")
                print(f"    工作流状态: {workflow.get('status')}")

            return app
        elif response.status_code == 404:
            print(f"❌ 应用不存在: {app_id}")
            return None
        else:
            print(f"❌ 获取失败: {response.text}")
            return None

    except Exception as e:
        print(f"❌ 异常: {e}")
        return None


def get_app_workflows(app_id):
    """获取指定应用关联的工作流列表"""
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://127.0.0.1')

    url = f"{base_url}/v1/apps/{app_id}/workflows"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    print("=" * 70)
    print(f"获取应用关联的工作流 - App ID: {app_id}")
    print("=" * 70)
    print(f"URL: {url}")
    print("-" * 70)

    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            workflows = data.get('data', [])

            print(f"\n✅ 找到 {len(workflows)} 个工作流:\n")
            for i, wf in enumerate(workflows, 1):
                print(f"{i}. 工作流ID: {wf.get('id')}")
                print(f"   工作流名称: {wf.get('name', 'N/A')}")
                print(f"   版本: {wf.get('version', 'N/A')}")
                print(f"   状态: {wf.get('status', 'N/A')}")
                print(f"   是否最新版本: {wf.get('is_latest', False)}")
                print("-" * 40)

            return workflows
        else:
            print(f"❌ 获取失败: {response.text}")
            return None

    except Exception as e:
        print(f"❌ 异常: {e}")
        return None


def get_app_api_keys(app_id):
    """获取应用的 API Keys"""
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://127.0.0.1')

    url = f"{base_url}/v1/apps/{app_id}/api-keys"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    print("=" * 70)
    print(f"获取应用 API Keys - App ID: {app_id}")
    print("=" * 70)
    print(f"URL: {url}")
    print("-" * 70)

    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            keys = data.get('data', [])

            if keys:
                print(f"\n✅ 找到 {len(keys)} 个 API Key:")
                for key in keys:
                    print(f"  API Key: {key.get('api_key', 'N/A')[:20]}...")
                    print(f"  名称: {key.get('name', 'N/A')}")
                    print(f"  创建时间: {key.get('created_at', 'N/A')}")
                    print(f"  最后使用: {key.get('last_used_at', '从未使用')}")
                    print("-" * 30)
            else:
                print("\n⚠️ 未找到 API Key，请先在控制台生成")
            return keys
        else:
            print(f"❌ 获取失败: {response.text}")
            return None

    except Exception as e:
        print(f"❌ 异常: {e}")
        return None


def get_workflow_info(workflow_id):
    """获取工作流详细信息（注意：这个端点可能不存在）"""
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://127.0.0.1')

    # 注意：Dify 可能没有直接通过 workflow_id 获取信息的端点
    # 这里尝试几种可能的路径
    endpoints = [
        f"{base_url}/v1/workflows/{workflow_id}",
        f"{base_url}/api/workflows/{workflow_id}",
    ]

    print("=" * 70)
    print(f"获取工作流信息 - Workflow ID: {workflow_id}")
    print("=" * 70)

    for endpoint in endpoints:
        headers = {"Authorization": f"Bearer {api_key}"}
        print(f"\n尝试: {endpoint}")

        try:
            response = requests.get(endpoint, headers=headers, timeout=30)
            print(f"状态码: {response.status_code}")
            if response.status_code == 200:
                print("✅ 成功获取!")
                print(json.dumps(response.json(), ensure_ascii=False, indent=2))
                return response.json()
        except Exception as e:
            print(f"错误: {e}")

    print("\n❌ 无法获取工作流信息")
    print("提示: Dify 可能不支持直接通过 workflow_id 查询")
    print("建议: 通过 App ID 来获取关联的工作流信息")
    return None


def test_info_endpoint():
    """测试 /v1/info 端点（根据你的原始需求）"""
    api_key = os.getenv('DIFY_API_KEY')
    base_url = os.getenv('DIFY_BASE_URL', 'http://127.0.0.1')

    url = f"{base_url}/v1/info"
    headers = {"Authorization": f"Bearer {api_key}"}

    print("=" * 70)
    print("测试 /v1/info 端点")
    print("=" * 70)
    print(f"URL: {url}")
    print("-" * 70)

    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"状态码: {response.status_code}")

        if response.status_code == 200:
            print("✅ 成功!")
            print(json.dumps(response.json(), ensure_ascii=False, indent=2))
        else:
            print(f"响应: {response.text}")
            print("\n提示: /v1/info 端点可能不存在，请使用 /v1/apps 替代")

    except Exception as e:
        print(f"异常: {e}")


def find_app_by_workflow_id(workflow_id):
    """通过工作流ID查找所属的App"""
    apps = get_all_apps()
    if not apps:
        return None

    print("=" * 70)
    print(f"查找 Workflow ID: {workflow_id} 所属的 App")
    print("=" * 70)

    for app in apps:
        app_id = app.get('id')
        print(f"\n检查 App: {app.get('name')} ({app_id})")

        workflows = get_app_workflows(app_id)
        if workflows:
            for wf in workflows:
                if wf.get('id') == workflow_id:
                    print(f"\n✅ 找到匹配!")
                    print(f"  Workflow ID: {workflow_id}")
                    print(f"  所属 App ID: {app_id}")
                    print(f"  所属 App 名称: {app.get('name')}")
                    return app

    print(f"\n❌ 未找到 Workflow ID: {workflow_id} 所属的 App")
    return None


if __name__ == "__main__":
    # 1. 测试 /v1/info 端点
    test_info_endpoint()

    print("\n" + "=" * 70)
    print("\n")

    # 2. 获取所有应用列表
    apps = get_all_apps()

    # 3. 如果有应用，获取第一个应用的详细信息
    if apps and len(apps) > 0:
        first_app_id = apps[0].get('id')
        print("\n")
        get_app_info(first_app_id)

        print("\n")
        get_app_workflows(first_app_id)

        print("\n")
        get_app_api_keys(first_app_id)

    # 4. 尝试查找特定 workflow_id 所属的 App
    print("\n")
    target_workflow_id = "d0f199ac-8472-4443-b98c-352abe40bc58"
    find_app_by_workflow_id(target_workflow_id)

    # 5. 直接获取工作流信息（可能不支持）
    print("\n")
    get_workflow_info(target_workflow_id)