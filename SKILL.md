---
name: scys_collector
description: 生财有术精华帖采集技能。当用户说"我要看一下今天生财有术的精华帖"、"采集一下生财有术精华帖"、"给我看看今天的生财有术精华帖"、"生财日报"或类似表达时触发此技能。自动采集生财有术网站的精华帖，整理成精美的日报格式发送给用户。
---

# 生财有术精华帖采集器

自动采集生财有术（scys.com）的精华帖，整理成日报格式发送给用户。

## 数据源

- **官网**: https://scys.com/
- **精华帖入口**: https://scys.com/search?pageScene=good
- **Cookie 配置**: `scripts/config.sh` 中的 `SCYS_COOKIE`

## 快速开始

### 使用脚本采集（推荐）

```bash
python /root/.hermes/skills/scys_collector/scripts/collector.py [页数]
```

- 默认采集 5 页（100 条）
- 示例：`python collector.py 10` 采集 10 页（200 条）

脚本会自动：
1. 加载 Cookie 配置
2. 调用 API 获取精华帖
3. 生成日报并保存

### 手动调用 API

**API 端点**: `POST https://scys.com/shengcai-web/client/search/contentSearch`

**请求头**:
```
Content-Type: application/json
X-TOKEN: <从Cookie中提取__user_token.v3的值>
Cookie: <完整Cookie>
Referer: https://scys.com/search
```

**请求参数**:
```json
{
  "keyword": "",
  "isNeedSceneCount": true,
  "pageScene": "good",
  "pageIndex": 1,
  "pageSize": 20,
  "displayMode": 2,
  "orderBy": "",
  "isNeedBannerInfo": false
}
```

**pageScene 参数**:
| 值 | 含义 | 数量 |
|---|---|---|
| `good` | 精华帖 | ~6862篇 |
| `all` | 全部帖子 | ~10000篇 |
| `topic` | 主题帖 | - |
| `winBid` | 中标帖 | - |
| `fxb` | 风向标 | - |
| `square` | 广场 | - |

**响应数据结构**:
```json
{
  "success": true,
  "data": {
    "topicDetailDTO": {
      "items": [
        {
          "topicDTO": {
            "topicId": "帖子ID",
            "showTitle": "标题",
            "articleContent": "正文内容(HTML)",
            "gmtCreate": 1704067200,
            "type": "talk",
            "isDigested": 1,
            "menuList": [{"key": 123, "value": "标签名"}],
            "likeCount": 10,
            "coinCount": 5,
            "commentsCount": 3,
            "readingCount": 100,
            "imageList": ["图片URL"],
            "aiSummaryContent": "<AI总结HTML>"
          },
          "topicUserDTO": {
            "name": "作者名",
            "avatar": "头像URL",
            "createUserLevel": 5
          }
        }
      ],
      "total": 6862
    }
  }
}
```

## 日报格式

```markdown
# 📊 生财有术精华日报
**日期**: YYYY-MM-DD

## 📈 今日概览
- 本次采集 X 篇精华帖
- 全部精华帖总数约 XXXX 篇

## 🔥 精选内容
### 1. 标题
**摘要**: 内容前250字...
📅 日期 | 👤 作者 | ❤️ 点赞 | 💰 赏钱 | 💬 评论
🏷️ #标签1# #标签2#
🔗 https://t.zscys.com/t/帖子ID

---

## 🤖 AI 总结精选
...

## 🏷️ 热门标签
- #标签# (X篇)

## 📌 相关链接
- 🌐 [生财有术官网](https://scys.com/)
- 🔍 [精华帖入口](https://scys.com/search?pageScene=good)
```

## 飞书链接提取规则

生财帖子的 `articleContent` 中，飞书链接可能出现在三种格式的标签中：

### 1. 标准 `<a>` 标签
```html
<a href="https://xxx.feishu.cn/wiki/xxx" target="_blank">点击查看</a>
```
**提取方式**: `re.findall(r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>', content)`

### 2. 自定义 `<e>` 标签（URL编码格式）
```html
<e type="web" href="https%3A%2F%2Fmy.feishu.cn%2Fwiki%2FGmYwwND2..." />
```
**特点**: href 中的 URL 经过 URL 编码（如 `%2F` → `/`）
**提取方式**:
```python
from urllib.parse import unquote
web_pattern = r'<e[^>]*type=["\']web["\'][^>]*href=["\']([^"\']+)["\'][^>]*>'
matches = re.findall(web_pattern, content, re.IGNORECASE)
for url in matches:
    if 'feishu.cn' in url.lower():
        url = unquote(url)  # 解码
        feishu_links.append(url)
```

### 3. 纯文本中的 URL
```html
<span>请移步飞书查阅 https://my.feishu.cn/docx/xxx</span>
```
**提取方式**: `re.findall(r'https?://[^\s<>"\'\)%]+feishu[^\s<>"\'\)]*', content)`

### 完整提取函数
```python
from urllib.parse import unquote
import re

def extract_feishu_links(html_content):
    """从生财帖子HTML内容中提取所有飞书链接"""
    if not html_content:
        return []

    feishu_links = []

    # 1. <a href="..."> 标签
    for url in re.findall(r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>', html_content, re.I):
        if 'feishu.cn' in url.lower():
            feishu_links.append(unquote(url).split('?')[0].lower())

    # 2. <e type="web" href="..."> 标签（URL编码格式）
    for url in re.findall(r'<e[^>]*type=["\']web["\'][^>]*href=["\']([^"\']+)["\'][^>]*>', html_content, re.I):
        if 'feishu.cn' in url.lower():
            feishu_links.append(unquote(unquote(url)).split('?')[0].lower())  # 双重解码

    # 3. 纯文本中的 URL
    for url in re.findall(r'https?://[^\s<>"\'\)%]+feishu[^\s<>"\'\)]*', html_content, re.I):
        feishu_links.append(unquote(url).split('?')[0].lower())

    # 去重，保持顺序
    seen = set()
    result = []
    for link in feishu_links:
        if link not in seen:
            seen.add(link)
            result.append(link)
    return result
```

### 注意事项
- **大小写**: 飞书链接可能大小写混合，提取后统一转小写比较
- **URL 参数**: 使用 `split('?')[0]` 去掉 `from=from_copylink` 等追踪参数
- **解码**: 使用 `urllib.parse.unquote()` 解码 URL 编码的链接

## 提取 Token 方法

```python
import re
import base64
import json

cookie = "..."  # 完整Cookie
token = None
for part in cookie.split(';'):
    if '__user_token.v3' in part:
        token = part.split('=')[1].strip()
        break

# 解码验证
parts = token.split('.')
payload = parts[1].replace('-', '+').replace('_', '/')
padding = 4 - len(payload) % 4
if padding < 4:
    payload += '=' * padding
user_data = json.loads(base64.b64decode(payload))
# user_data['user_id'], user_data['nickname'] 等
```

## 触发关键词

- "生财有术精华帖"
- "生财精华"
- "我要看一下今天生财"
- "采集一下生财"
- "生财日报"
- "看看生财"

## 注意事项

1. **Cookie 有效期**: Token 通常有有效期限制，过期后需要重新登录获取
2. **内容清理**: `articleContent` 包含 HTML 标签，使用 `re.sub(r'<[^>]+>', '', content)` 清理
3. **请求频率**: 建议每页间隔 0.3 秒，避免被限流
4. **图片 URL**: 图片 URL 有时效性，建议尽快使用或下载
5. **AI 总结**: 部分帖子有 AI 生成的一句话总结，在 `aiSummaryContent` 字段

## 文件结构

```
scys_collector/
├── SKILL.md           # 本文档
└── scripts/
    ├── config.sh      # Cookie 配置
    └── collector.py   # 采集脚本
```
