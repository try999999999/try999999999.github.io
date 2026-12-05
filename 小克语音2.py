import os
import requests
import re
import datetime
from flask import Flask, send_from_directory, render_template_string, request, jsonify

# 1. 你的基础配置
API_KEY = "sk-E3JJrRRsC1O68qJlKdY3EgdpqrVn6fUmkT7LHEVJHh5MmGVe"
url = "https://api.openai-next.com/v1/chat/completions"
MODEL_NAME = "gpt-4o"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# ==========================================
# 前端网页（带按钮的精美 UI）
# ==========================================
app = Flask(__name__)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>小克复盘助手</title>
    <style>
        body { font-family: 'Microsoft YaHei', sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; background-color: #f4f6f9; }
        .chat-box { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); min-height: 200px; margin-bottom: 20px; white-space: pre-wrap; line-height: 1.6;}
        .controls { display: flex; gap: 10px; }
        input[type="text"] { flex: 1; padding: 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 16px; }
        button { padding: 12px 24px; background-color: #007bff; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer; }
        button:hover { background-color: #0056b3; }
        .play-btn { background-color: #28a745; margin-top: 15px; display: none; } /* 初始隐藏 */
        .play-btn:hover { background-color: #218838; }
    </style>
</head>
<body>
    <h2>❄️ 小克 - 极速复盘终端</h2>
    <div class="chat-box" id="reply-text">等待输入...</div>

    <div class="controls">
        <input type="text" id="user-input" placeholder="输入你今天做了什么..." onkeypress="handleKeyPress(event)">
        <button onclick="sendMessage()">发送</button>
    </div>

    <!-- 只有文字回复后，这个按钮才会显示 -->
    <button class="play-btn" id="play-btn" onclick="playAudio()">🔊 朗读这段复盘</button>

    <script>
        let lastReply = "";

        function handleKeyPress(e) {
            if (e.key === 'Enter') sendMessage();
        }

        async function sendMessage() {
            const input = document.getElementById('user-input');
            const text = input.value.trim();
            if (!text) return;

            document.getElementById('reply-text').innerText = "小克正在分析...";
            document.getElementById('play-btn').style.display = 'none';
            input.value = '';

            const response = await fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: text})
            });
            const data = await response.json();

            document.getElementById('reply-text').innerText = data.reply;
            lastReply = data.reply;

            // 显示语音播放按钮
            document.getElementById('play-btn').style.display = 'inline-block';
        }

        async function playAudio() {
            const btn = document.getElementById('play-btn');
            btn.innerText = "⏳ 正在合成...";

            const response = await fetch('/tts', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({text: lastReply})
            });
            const data = await response.json();

            if (data.audio_url) {
                const audio = new Audio(data.audio_url);
                audio.play();
                btn.innerText = "🔊 朗读这段复盘";
            } else {
                alert("语音合成失败，请检查后台！");
                btn.innerText = "🔊 朗读这段复盘";
            }
        }
    </script>
</body>
</html>
"""

messages = [
    {
        "role": "system",
        "content": "你叫小克，性格极其高冷、专业、极度理智。回答必须简明扼要，一针见血。请务必在开头加上[高冷]等情绪标签。"
    }
]


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/chat', methods=['POST'])
def chat():
    user_text = request.json.get('message')
    messages.append({"role": "user", "content": user_text})

    payload = {"model": MODEL_NAME, "max_tokens": 1000, "messages": messages, "stream": False}
    res = requests.post(url, headers=HEADERS, json=payload)

    if res.status_code == 200:
        reply = res.json()["choices"][0]["message"]["content"]
        messages.append({"role": "assistant", "content": reply})
        return jsonify({"reply": reply})
    else:
        messages.pop()
        return jsonify({"reply": "❌ 大模型接口报错"})


@app.route('/tts', methods=['POST'])
def tts():
    text = request.json.get('text')
    clean_text = re.sub(r'\[.*?\]', '', text).strip()

    tts_payload = {
        "model": "qwen3-tts-flash",
        "voice": "Cherry",
        "input": clean_text,
        "response_format": "mp3"
    }

    try:
        res = requests.post("https://api.openai-next.com/v1/audio/speech", headers=HEADERS, json=tts_payload)
        if res.status_code == 200:
            time_str = datetime.datetime.now().strftime("%H%M%S")
            file_name = f"speech_{time_str}.mp3"
            with open(file_name, "wb") as f:
                f.write(res.content)
            # 返回音频文件的 URL 给前端
            return jsonify({"audio_url": f"/audio/{file_name}"})
    except Exception as e:
        pass

    return jsonify({"audio_url": None})


@app.route('/audio/<filename>')
def get_audio(filename):
    return send_from_directory(os.getcwd(), filename)


if __name__ == "__main__":
    print("🌐 网页已启动，请用浏览器打开: http://127.0.0.1:5000")
    app.run(port=5000, debug=False)


