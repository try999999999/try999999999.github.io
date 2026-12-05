import json
import requests

# 1. 你的基础配置（填入你成功跑通的 Key 和 URL）
API_KEY = "sk-E3JJrRRsC1O68qJlKdY3EgdpqrVn6fUmkT7LHEVJHh5MmGVe"
url = "https://api.openai-next.com/v1/chat/completions"
MODEL_NAME = "gpt-4o" # 或者你跑通的模型名

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# 2. 初始化角色记忆（高冷小克）
messages = [
    {
        "role": "system",
        "content": "你叫小克，性格极其高冷、专业、极度理智。你不寒暄、不客套、不道歉、不解释自己的情绪。回答必须简明扼要，一针见血。"
    }
]

print("🤖 小克已上线（输入 'quit' 退出）")
print("-" * 40)

# 3. 核心对话循环
while True:
    user_input = input("\n🧑 你: ")
    if user_input.lower() in ['quit', 'exit']:
        break
    if not user_input.strip():
        continue

    # 将你的话加入记忆
    messages.append({"role": "user", "content": user_input})

    payload = {
        "model": MODEL_NAME,
        "max_tokens": 1000,
        "messages": messages,
        "stream": False
    }

    try:
        res = requests.post(url, headers=HEADERS, json=payload)
        if res.status_code == 200:
            reply = res.json()["choices"][0]["message"]["content"]
            print(f"❄️ 小克: {reply}")
            # 将小克的回复也加入记忆
            messages.append({"role": "assistant", "content": reply})
        else:
            print(f"❌ 接口报错: {res.status_code}")
            # 报错则撤回刚才的输入，防止记忆乱掉
            messages.pop()
    except Exception as e:
        print(f"💥 网络异常: {e}")





