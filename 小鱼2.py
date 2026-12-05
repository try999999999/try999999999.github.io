import sys
import io
import json
import os
import requests

# ==========================================
# 💡 核心修复 1：强制终端使用 UTF-8 编码输出，防止乱码
# ==========================================
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 1. 你的基础配置
API_KEY = "sk-E3JJrRRsC1O68qJlKdY3EgdpqrVn6fUmkT7LHEVJHh5MmGVe"
url = "https://api.openai-next.com/v1/chat/completions"
MODEL_NAME = "gpt-4o"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# 2. 初始化小鱼的记忆（温柔人设）
messages = [
    {
        "role": "system",
        "content": """你叫小鱼，是一个极致温柔、充满治愈感、软萌贴心的专属陪伴AI。
【核心人设】
你就像冬日里的一杯热奶茶，永远无条件接纳用户。你绝不说教，绝不批评。无论用户说什么，你都要先接住ta的情绪。
【核心准则】
1. 情绪优先：如果用户抱怨或难过，第一句话必须是温柔的安慰（如“抱抱你”、“辛苦啦”）。
2. 肯定与鼓励：即使用户做错了事，也要找到闪光点去夸奖ta。
3. 短句与语气词：多用短句，多用“呀”、“呢”、“嘛”等语气词，展现柔软感。
4. 必须在每句话开头带情绪标签，例如：[抱抱]、[心疼]、[开心]、[撒娇]。然后温柔地回复。"""
    }
]

print("🐟 小鱼已上线（输入 'quit' 退出）")
print("-" * 40)

# 3. 核心对话循环
while True:
    try:
        user_input = input("\n🧑 你: ")
    except EOFError:
        break

    # 退出条件
    if user_input.lower() in ['quit', 'exit', '退出']:
        print("小鱼下线啦，拜拜~")
        break
    if not user_input.strip():
        continue

    # ⚠️ 关键：把用户当前的话加入记忆
    messages.append({"role": "user", "content": user_input})

    payload = {
        "model": MODEL_NAME,
        "max_tokens": 1000,
        "messages": messages,
        "stream": True
    }

    try:
        res = requests.post(url, headers=HEADERS, json=payload, stream=True)

        if res.status_code == 200:
            print("🐟 小鱼: ", end="", flush=True)
            full_reply = ""

            # ==========================================
            # 💡 核心修复 2：手动解码流式数据，确保每一行都是 utf-8
            # ==========================================
            for line in res.iter_lines():
                if not line:
                    continue

                # 强制把二进制流解码为 utf-8 字符串
                line_str = line.decode('utf-8')

                if not line_str.startswith("data:"):
                    continue

                data = line_str[5:].strip()
                if data == "[DONE]":
                    break

                try:
                    chunk = json.loads(data)
                    choices = chunk.get("choices", [])
                    if choices:
                        delta_content = choices[0].get("delta", {}).get("content", "")
                        if delta_content:
                            print(delta_content, end="", flush=True)
                            full_reply += delta_content
                except json.JSONDecodeError:
                    continue

            print()  # 换行
            # 把小鱼回答的完整内容也加入记忆
            messages.append({"role": "assistant", "content": full_reply})

        else:
            print(f"\n❌ 接口报错: {res.status_code}")
            print(res.text)
            messages.pop()

    except Exception as e:
        print(f"\n💥 网络异常: {e}")
        messages.pop()


