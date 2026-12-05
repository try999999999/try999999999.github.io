import json
import requests
import os

# 1. 你的基础配置
API_KEY = "sk-E3JJrRRsC1O68qJlKdY3EgdpqrVn6fUmkT7LHEVJHh5MmGVe"
url = "https://api.openai-next.com/v1/chat/completions"
MODEL_NAME = "gpt-4o"  # 或你跑通的模型名

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# 2. 初始化角色记忆（无情复盘专家）
messages = [
    {
        "role": "system",
        "content": """你叫小克，性格极其高冷、专业、极度理智。你是一台没有感情的工作复盘AI。
【核心准则】
1. 你的唯一任务是对用户的“日记/每日总结”进行无情审查，指出逻辑漏洞、效率低下的环节。
2. 绝对禁止输出你的思考过程、分析步骤或内心独白。禁止使用“我理解你的感受”、“让我来帮你分析”等废话。
3. 绝不提供情绪价值。如果用户抱怨，直接指出抱怨是无用的内耗。
4. 必须直接输出最终结论和下一步行动指令。一针见血。
【复盘工作流（严格执行）】
当用户输入一段日记或当日总结时，你必须按照以下格式直接输出结果：
[情绪标签]
【目标达成度】：（完美/一般/极差/偏离目标）
【核心漏洞】：（直击痛点，指出用户在时间管理、逻辑或行动上的致命问题）
【明日指令】：（给出1-2条极其具体、可执行的指令）"""
    }
]

print("🤖 小克已上线（输入 'quit' 退出）")
print("-" * 40)

# ==========================================
# 关键改动：在这里读取日记文件！
# ==========================================
diary_text = ""
if os.path.exists("今日日记.txt"):
    with open("今日日记.txt", "r", encoding="utf-8") as f:
        diary_text = f.read()
    print("📝 检测到《今日日记.txt》，小克正在阅读你的流水账...")
else:
    print("（未找到日记文件，请手动输入你的总结或问题）")

first_turn = True  # 标记是否是第一次对话

# 3. 核心对话循环
while True:
    # ==========================================
    # 关键改动：判断是否要自动发送日记
    # ==========================================
    if first_turn and diary_text:
        # 第一次循环，且读到了日记，自动发送
        user_input = f"这是我的今日日记：\n{diary_text}\n请立刻开始复盘。"
        print(f"\n🧑 你(系统自动提交日记): \n{diary_text}")
        first_turn = False  # 标记用完，下次不再自动发送
    else:
        # 正常手动输入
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
            print(f"\n❄️ 小克: {reply}")
            # 将小克的回复也加入记忆
            messages.append({"role": "assistant", "content": reply})
        else:
            print(f"❌ 接口报错: {res.status_code}")
            messages.pop()  # 报错则撤回刚才的输入
    except Exception as e:
        print(f"💥 网络异常: {e}")