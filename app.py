import os
import logging
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory

from engine import dify_query, search_and_classify, reasoned_answer

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', static_url_path='')


def chat(query):
    """处理完整的聊天流程：Dify → 向量检索 → 推理回答。"""
    logger.info(f"收到新查询: {query}")

    try:
        query_list = dify_query(query)
        context = search_and_classify(query_list)
        answer = reasoned_answer(query, context)

        return {
            "answer": answer,
            "debug": {
                "dify_queries": query_list,
                "milvus_context": context
            }
        }

    except Exception as e:
        logger.error(f"chat 执行失败: {e}")
        return {
            "answer": "抱歉，处理您的查询时出现了问题。请稍后再试。",
            "debug": {"error": str(e)}
        }


@app.route('/api/chat', methods=['POST'])
def handle_chat():
    try:
        data = request.json
        query = data.get('query', '')

        if not query:
            return jsonify({"error": "查询不能为空"}), 400

        result = chat(query)
        return jsonify(result)

    except Exception as e:
        logger.error(f"API请求处理失败: {e}")
        return jsonify({
            "answer": "服务器处理请求时出错",
            "error": str(e)
        }), 500


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)


def test_cli():
    query = input("请输入查询: ")
    result = chat(query)
    print("\n回答:", result["answer"])
    print("\n调试信息:")
    print("Dify查询:", result["debug"]["dify_queries"])
    print("Milvus上下文:", result["debug"]["milvus_context"])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='智能问答系统')
    parser.add_argument('--mode', type=str, default='server', choices=['server', 'cli'],
                        help='运行模式: server (Web服务) 或 cli (命令行界面)')
    parser.add_argument('--port', type=int, default=5000, help='Web服务器端口')
    parser.add_argument('--debug', action='store_true', help='是否启用Flask调试模式')

    args = parser.parse_args()

    if args.mode == 'server':
        logger.info(f"启动Web服务，端口: {args.port}")

        static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
        if not os.path.exists(static_dir):
            os.makedirs(static_dir)

        index_path = os.path.join(static_dir, 'index.html')
        if not os.path.exists(index_path):
            with open(index_path, 'w', encoding='utf-8') as f:
                f.write(_DEFAULT_HTML)
            logger.info(f"创建默认首页: {index_path}")

        app.run(host='0.0.0.0', port=args.port, debug=args.debug)
    else:
        logger.info("启动命令行测试模式")
        test_cli()


_DEFAULT_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智能问答系统</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/axios/1.3.4/axios.min.js"></script>
    <style>
        body{font-family:'PingFang SC','Microsoft YaHei',sans-serif;margin:0;padding:0;background-color:#f5f5f5;color:#333}
        .container{max-width:1000px;margin:0 auto;padding:20px;display:flex;flex-direction:column;height:100vh}
        .header{background-color:#1890ff;color:white;padding:15px 20px;border-radius:8px 8px 0 0;display:flex;justify-content:space-between;align-items:center}
        .header h1{margin:0;font-size:1.5rem}
        .chat-area{flex:1;background-color:white;border-left:1px solid #e8e8e8;border-right:1px solid #e8e8e8;overflow-y:auto;padding:20px}
        .message{margin-bottom:15px;display:flex}
        .user-message{justify-content:flex-end}
        .bot-message{justify-content:flex-start}
        .message-content{max-width:70%;padding:10px 15px;border-radius:18px;word-wrap:break-word}
        .user-message .message-content{background-color:#1890ff;color:white;border-bottom-right-radius:4px}
        .bot-message .message-content{background-color:#f0f0f0;color:#333;border-bottom-left-radius:4px}
        .input-area{display:flex;padding:15px;background-color:white;border-top:1px solid #e8e8e8;border-radius:0 0 8px 8px}
        .input-area input{flex:1;padding:10px 15px;border:1px solid #d9d9d9;border-radius:4px;font-size:1rem;margin-right:10px}
        .input-area button{background-color:#1890ff;color:white;border:none;border-radius:4px;padding:10px 20px;cursor:pointer;font-size:1rem}
        .input-area button:hover{background-color:#40a9ff}
        .input-area button:disabled{background-color:#bfbfbf;cursor:not-allowed}
        .debug-panel{background-color:#f9f9f9;border:1px solid #ddd;border-radius:4px;padding:10px;margin-top:10px;display:none}
        .debug-toggle{background:none;border:none;color:#1890ff;cursor:pointer;font-size:0.8rem}
    </style>
</head>
<body>
<div class="container">
    <div class="header"><h1>智能信息查询助手</h1><button class="debug-toggle" onclick="toggleDebug()">调试面板</button></div>
    <div class="chat-area" id="chatArea">
        <div class="message bot-message"><div class="message-content">您好！我是您的智能助手，可以帮您查询相关信息。请问有什么可以帮您？</div></div>
    </div>
    <div class="debug-panel" id="debugPanel"><h3>调试信息</h3><div id="debugInfo"></div></div>
    <div class="input-area">
        <input type="text" id="userInput" placeholder="请输入您的问题..." onkeypress="handleKeyPress(event)">
        <button id="sendButton" onclick="sendMessage()">发送</button>
    </div>
</div>
<script>
let isProcessing=false;
function toggleDebug(){var p=document.getElementById('debugPanel');p.style.display=(p.style.display==='none'||p.style.display==='')?'block':'none'}
function appendMessage(t,u){var a=document.getElementById('chatArea'),m=document.createElement('div');m.className=u?'message user-message':'message bot-message';var c=document.createElement('div');c.className='message-content';c.textContent=t;m.appendChild(c);a.appendChild(m);a.scrollTop=a.scrollHeight}
function appendDebugInfo(t){var d=document.getElementById('debugInfo'),p=document.createElement('p');p.textContent=t;d.appendChild(p)}
function sendMessage(){if(isProcessing)return;var i=document.getElementById('userInput'),q=i.value.trim();if(q==='')return;appendMessage(q,true);i.value='';isProcessing=true;document.getElementById('sendButton').disabled=true;axios.post('/api/chat',{query:q}).then(function(r){appendMessage(r.data.answer,false);if(r.data.debug){appendDebugInfo('Dify 查询: '+JSON.stringify(r.data.debug.dify_queries));appendDebugInfo('Milvus 上下文: '+JSON.stringify(r.data.debug.milvus_context))}}).catch(function(){appendMessage('抱歉，处理您的请求时出现了问题，请稍后再试。',false)}).finally(function(){isProcessing=false;document.getElementById('sendButton').disabled=false})}
function handleKeyPress(e){if(e.key==='Enter')sendMessage()}
</script>
</body>
</html>"""
