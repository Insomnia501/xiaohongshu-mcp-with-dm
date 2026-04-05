import json
import subprocess
import time
import sys

def main():
    print("⏳ 正在搜索“跨境电商”大V...")
    # 1. 搜索跨境电商
    result = subprocess.run(
        ["venv/bin/python", "scripts/xhs_client.py", "search", "跨境电商", "--json"],
        capture_output=True,
        text=True
    )
    
    try:
        # 去掉前面的终端警告日志，只截取有效的 JSON
        output = result.stdout
        json_str = output[output.find('{'):]
        data = json.loads(json_str)
        feeds = data.get("data", {}).get("feeds", [])
    except Exception as e:
        print(f"解析搜索结果失败: {e}")
        return

    # 提取前 5 个不重复的作者，通过点赞数过滤（大致筛选高粉）
    authors = []
    for feed in feeds:
        card = feed.get("noteCard", {})
        interact = card.get("interactInfo", {})
        likes = int(interact.get("likedCount", "0"))
        # 简单过滤，点赞＞10往往粉丝也不少，由于接口不直接透出粉丝数，这里优先选高赞博主
        author = card.get("user", {}).get("nickname")
        
        if author and author not in authors and likes > 50:
            authors.append(author)
        if len(authors) >= 5:
            break

    # 补充不足的（如果高赞不够 5 个）
    for feed in feeds:
        if len(authors) >= 5: break
        author = feed.get("noteCard", {}).get("user", {}).get("nickname")
        if author and author not in authors:
            authors.append(author)

    print(f"🎯 找到了 5 个目标博主: {authors}")
    print("⚠️ 警告：屏幕即将被自动化接管，请双手离开键盘和鼠标！5秒后开始执行...")
    time.sleep(5)

    # 2. 依次发送私信
    for i, author in enumerate(authors):
        print(f"\n[{i+1}/5] 正在向 {author} 发送私信...")
        # 调用 client 进行发送
        subprocess.run(["venv/bin/python", "scripts/xhs_client.py", "dm", author, "你好！"])
        # 防止发信过快被小红书风控，间隔 5 秒
        time.sleep(5)

    print("✅ 批量发送任务执行完毕！")

if __name__ == "__main__":
    main()
