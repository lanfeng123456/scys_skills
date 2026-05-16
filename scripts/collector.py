#!/usr/bin/env python3
"""
生财有术精华帖采集器
使用方法: python3 collector.py [页数]
默认采集5页(100条)
"""

import asyncio
import httpx
import json
import re
import sys
from datetime import datetime
from collections import Counter

# Cookie 配置 - 从 config.sh 读取
COOKIE_FILE = '/root/.openclaw/workspace/skills/scys_collector/scripts/config.sh'

def load_cookie():
    """从 config.sh 加载 Cookie"""
    try:
        with open(COOKIE_FILE, 'r') as f:
            content = f.read()
        match = re.search(r'SCYS_COOKIE="([^"]+)"', content)
        if match:
            return match.group(1)
    except:
        pass
    return None

def extract_token(cookie):
    """从 Cookie 中提取 JWT token"""
    if not cookie:
        return None
    for part in cookie.split(';'):
        if '__user_token.v3' in part:
            return part.split('=')[1].strip()
    return None

def decode_token(token):
    """解码 JWT token 获取用户信息"""
    if not token:
        return None
    try:
        import base64
        parts = token.split('.')
        if len(parts) >= 2:
            payload = parts[1].replace('-', '+').replace('_', '/')
            padding = 4 - len(payload) % 4
            if padding < 4:
                payload += '=' * padding
            return json.loads(base64.b64decode(payload))
    except:
        pass
    return None

async def collect_notes(cookie, token, pages=5, page_size=20):
    """采集精华帖"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Content-Type': 'application/json',
        'Referer': 'https://scys.com/search',
        'X-TOKEN': token,
        'Cookie': cookie
    }

    all_notes = []

    async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
        for page in range(1, pages + 1):
            payload = {
                "keyword": "",
                "isNeedSceneCount": True,
                "pageScene": "good",
                "pageIndex": page,
                "pageSize": page_size,
                "displayMode": 2,
                "orderBy": "",
                "isNeedBannerInfo": False
            }

            try:
                response = await client.post(
                    'https://scys.com/shengcai-web/client/search/contentSearch',
                    headers=headers,
                    json=payload
                )

                if response.status_code == 200:
                    data = response.json()
                    if data.get('success'):
                        items = data.get('data', {}).get('topicDetailDTO', {}).get('items', [])
                        total = data.get('data', {}).get('topicDetailDTO', {}).get('total', 0)

                        for item in items:
                            topic = item.get('topicDTO', {})
                            user = item.get('topicUserDTO', {})

                            ts = topic.get('gmtCreate', 0)
                            if ts:
                                dt = datetime.fromtimestamp(ts)
                                date_str = dt.strftime('%Y-%m-%d')
                                time_str = dt.strftime('%H:%M')
                            else:
                                date_str = '未知'
                                time_str = '未知'

                            note = {
                                'id': topic.get('topicId', ''),
                                'title': topic.get('showTitle', '无标题'),
                                'content': topic.get('articleContent', ''),
                                'type': topic.get('type', ''),
                                'date': date_str,
                                'time': time_str,
                                'author': user.get('name', '匿名'),
                                'level': user.get('createUserLevel', 0),
                                'menu_list': [m.get('value', '') for m in topic.get('menuList', [])],
                                'like_count': topic.get('likeCount', 0),
                                'coin_count': topic.get('coinCount', 0),
                                'comment_count': topic.get('commentsCount', 0),
                                'read_count': topic.get('readingCount', 0),
                                'images': topic.get('imageList', [])[:3],
                                'ai_summary': topic.get('aiSummaryContent', ''),
                                'feishu_links': extract_feishu_links(topic.get('articleContent', '')),
                            }
                            all_notes.append(note)

                        print(f"✅ 第 {page} 页: 采集 {len(items)} 条, 累计 {len(all_notes)} 条")

                        if len(items) < page_size:
                            break
                    else:
                        print(f"❌ 第 {page} 页: API 返回失败 - {data.get('message')}")
                else:
                    print(f"❌ 第 {page} 页: HTTP {response.status_code}")

            except Exception as e:
                print(f"❌ 第 {page} 页: 错误 - {e}")

            await asyncio.sleep(0.3)  # 避免请求过快

    return all_notes

def extract_feishu_links(raw_content):
    """Extract feishu/larksuite links from post content."""
    import urllib.parse
    links = []
    # Find feishu links in text and href attributes
    patterns = [
        r'https?://[^\s"\'<>]*feishu\.cn[^\s"\'<>]*',
        r'https?://[^\s"\'<>]*larksuite\.com[^\s"\'<>]*',
    ]
    for p in patterns:
        links.extend(re.findall(p, raw_content))
    # Also check href attributes
    href_links = re.findall(r'href=["\']([^"\']*(?:feishu|larksuite)[^"\']*)["\']', raw_content)
    links.extend(href_links)
    # URL-decode and dedupe
    decoded = []
    seen = set()
    for link in links:
        # Remove trailing punctuation
        link = link.rstrip('.,;:，。；：')
        # URL decode if needed
        if '%' in link:
            try:
                link = urllib.parse.unquote(link)
            except:
                pass
        # Remove query params that are just tracking
        link = re.sub(r'\?from=from_copylink$', '', link)
        link = re.sub(r'\?from=from_wechat$', '', link)
        if link not in seen:
            seen.add(link)
            decoded.append(link)
    return decoded


def generate_report(notes, total_count=0):
    """生成日报 - 格式：标题 + 内容总结 + 飞书原文链接"""
    today = datetime.now().strftime('%Y-%m-%d')
    now = datetime.now().strftime('%H:%M')

    report = f"📌 生财有术精华日报 | {today} {now}\n"
    report += f"共 {len(notes)} 篇精华帖\n"
    report += '─' * 40 + "\n\n"

    for i, note in enumerate(notes, 1):
        title = note['title'].replace('#风向标#', '').replace('#信息差#', '').strip()
        if len(title) > 60:
            title = title[:60] + '...'

        content = note['content'] or ''
        content = re.sub(r'<[^>]+>', '', content).strip()
        content = re.sub(r'\s+', ' ', content)
        if len(content) > 300:
            content = content[:300] + '...'

        report += f"{i}. {title}\n"
        if content and content != '...':
            report += f"   {content}\n"
        # Feishu links
        feishu_links = note.get('feishu_links', [])
        if feishu_links:
            for link in feishu_links:
                report += f"   📎 飞书原文: {link}\n"
        report += "\n"

    report += '─' * 40 + "\n"
    report += "🤖 小聪自动采集整理"
    return report

async def main():
    pages = 5
    if len(sys.argv) > 1:
        try:
            pages = int(sys.argv[1])
        except ValueError:
            print("❌ 页数参数无效", file=sys.stderr)
            sys.exit(1)

    cookie = load_cookie()
    if not cookie:
        print(
            "❌ 未配置 Cookie！\n"
            "   请编辑 scripts/config.sh，填入 SCYS_COOKIE\n"
            "   获取方式：浏览器登录 scys.com → F12 → Network → 复制 Cookie",
            file=sys.stderr,
        )
        sys.exit(1)

    token = extract_token(cookie)
    if not token:
        print("⚠️  Cookie 中未找到 token，可能影响采集效果", file=sys.stderr)

    # Decode token for info
    token_info = decode_token(token)
    if token_info:
        print(f"🔑 当前用户: {token_info.get('nickname', '未知')}")

    print(f"📄 开始采集，共 {pages} 页...\n")

    notes = await collect_notes(cookie, token, pages=pages)

    if not notes:
        print("❌ 未采集到任何内容，请检查 Cookie 是否有效", file=sys.stderr)
        sys.exit(1)

    report = generate_report(notes)

    # Save to file
    output_path = '/tmp/scys_daily_report.txt'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n💾 日报已保存至: {output_path}")
    print(f"📊 共采集 {len(notes)} 篇精华帖\n")
    print(report)

if __name__ == "__main__":
    asyncio.run(main())
