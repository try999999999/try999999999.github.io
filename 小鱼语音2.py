import os
import json
import requests
import re
from flask import Flask, request, jsonify, Response

app = Flask(__name__)

API_KEY = "sk-E3JJrRRsC1O68qJlKdY3EgdpqrVn6fUmkT7LHEVJHh5MmGVe"
url = "https://api.openai-next.com/v1/chat/completions"
MODEL_NAME = "gpt-4o"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

messages = [
    {
        "role": "system",
        "content": "你叫小鱼，是一个极致温柔、充满治愈感、软萌贴心的专属陪伴AI。你绝不说教，绝不批评。无论用户说什么，你都要先接住ta的情绪。第一句话必须是温柔的安慰。必须在每句话开头带情绪标签，例如：[抱抱]、[心疼]、[开心]。"
    }
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>小鱼 - 伴你左右</title>
    <style>
        body { background: linear-gradient(135deg, #fff0f5 0%, #fdfbfb 100%); font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; display: flex; flex-direction: column; align-items: center; padding-top: 60px; margin: 0; }
        .header { font-size: 36px; font-weight: bold; color: #ff8c94; margin-bottom: 10px; display: flex; align-items: center; gap: 10px; }
        .sub-header { color: #b0b0b0; font-size: 16px; margin-bottom: 30px; }
        .chat-box { background-color: #ffffff; width: 700px; min-height: 250px; border-radius: 30px; box-shadow: 0 10px 40px rgba(255, 182, 193, 0.15); padding: 30px; margin-bottom: 25px; font-size: 17px; color: #555; line-height: 1.8; white-space: pre-wrap; border: 2px solid #ffe4e1; }
        .input-area { display: flex; width: 700px; gap: 15px; margin-bottom: 25px; }
        .input-area input { flex: 1; padding: 15px 25px; border: 2px solid #ffd1dc; border-radius: 40px; font-size: 16px; outline: none; background-color: #fffafb; }
        .input-area button { padding: 0 35px; background-color: #ff8c94; color: white; border: none; border-radius: 40px; font-size: 16px; font-weight: bold; cursor: pointer; }
        .play-btn { background-color: #a8e6cf; color: #2d3436; border: none; padding: 15px 40px; border-radius: 40px; font-size: 16px; font-weight: bold; cursor: pointer; display: none; align-items: center; gap: 10px; }
    </style>
</head>
<body>
    <div class="header">🐟 小鱼 - 伴你左右</div>
    <div class="sub-header">无论今天发生了什么，我都在这里听你说哦~</div>
    <div class="chat-box" id="chat-box">你好呀，今天过得开心吗？</div>
    <div class="input-area">
        <input type="text" id="user-input" placeholder="把心里话悄悄告诉小鱼吧..." onkeypress="handleKeyPress(event)">
        <button onclick="sendMessage()">发送</button>
    </div>
    <div>
        <button class="play-btn" id="play-btn" onclick="playVoice()">🎙️ 听小鱼温柔地说</button>
    </div>
    <script>
        let currentReply = "";
        function handleKeyPress(e) { if (e.key === 'Enter') sendMessage(); }
        async function sendMessage() {
            const input = document.getElementById('user-input');
            const text = input.value.trim();
            if (!text) return;
            const chatBox = document.getElementById('chat-box');
            const playBtn = document.getElementById('play-btn');
            chatBox.innerText = "小鱼正在认真听你说话...";
            input.value = "";
            playBtn.style.display = "none";
            try {
                const response = await fetch('/chat', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text: text })
                });
                const data = await response.json();
                if (response.ok) {
                    currentReply = data.reply;
                    chatBox.innerText = currentReply;
                    playBtn.style.display = "flex"; 
                } else { chatBox.innerText = "呜，小鱼卡住了: " + data.error; }
            } catch (error) { chatBox.innerText = "网络断开啦: " + error; }
        }
        async function playVoice() {
            const playBtn = document.getElementById('play-btn');
            if (!currentReply) return;
            playBtn.innerHTML = "⏳ 小鱼正在准备声音...";
            playBtn.disabled = true;
            try {
                const response = await fetch('/tts', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text: currentReply })
                });
                if (response.ok) {
                    const blob = await response.blob();
                    const audioUrl = URL.createObjectURL(blob);
                    const audio = new Audio(audioUrl);
                    audio.play();
                    playBtn.innerHTML = "🎧 正在播放...";
                    audio.onended = () => { playBtn.innerHTML = "🎙️ 听小鱼温柔地说"; playBtn.disabled = false; };
                } else { alert("声音生成失败啦~"); playBtn.innerHTML = "🎙️ 听小鱼温柔地说"; playBtn.disabled = false; }
            } catch (error) { alert("网络错误: " + error); playBtn.innerHTML = "🎙️ 听小鱼温柔地说"; playBtn.disabled = false; }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return HTML_TEMPLATE

@app.route('/chat', methods=['POST'])
def chat():
    user_text = request.json.get('text')
    messages.append({"role": "user", "content": user_text})
    payload = {"model": MODEL_NAME, "max_tokens": 1000, "messages": messages, "stream": False}
    try:
        res = requests.post(url, headers=HEADERS, json=payload)
        if res.status_code == 200:
            reply = res.json()["choices"][0]["message"]["content"]
            messages.append({"role": "assistant", "content": reply})
            return jsonify({"reply": reply})
        else:
            return jsonify({"error": f"API报错: {res.status_code}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/tts', methods=['POST'])
def tts():
    text = request.json.get('text')
    clean_text = re.sub(r'\[.*?\]', '', text).strip()
    tts_payload = {"model": "qwen3-tts-flash", "voice": "Cherry", "input": clean_text, "response_format": "mp3"}
    try:
        res = requests.post("https://api.openai-next.com/v1/audio/speech", headers=HEADERS, json=tts_payload)
        if res.status_code == 200:
            return Response(res.content, mimetype="audio/mpeg")
        else:
            return jsonify({"error": "TTS失败"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("=======================================")
    print("🚀 请复制这个网址到浏览器打开：")
    print("👉 http://127.0.0.1:5001 👈")
    print("=======================================")
    # 🌟 注意看这里：端口改成了 5001
    app.run(debug=True, port=5001)