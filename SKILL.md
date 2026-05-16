---
name: scys_collector
description: 生财有术精华帖采集技能。当用户说"我要看一下今天生财有术的精华帖"、"采集一下生财有术精华帖"、"给我看看今天的生财有术精华帖"、"生财日报"、"最近X天生财精华"或类似表达时触发此技能。自动采集生财有术网站的精华帖，整理成日报格式发送给用户。
---

# 生财有术精华帖采集器

自动采集生财有术（scys.com）的精华帖，整理成日报格式发送给用户。

## 数据源

- **官网**: https://scys.com/
- **精华帖入口**: https://scys.com/search?pageScene=good
- **API**: `POST https://scys.com/shengcai-web/client/search/contentSearch`
- **Cookie 配置**: `scripts/config.sh` 中的 `SCYS_COOKIE`

## 快速开始

```bash
python3 scripts/collector.py [页数]
```

默认采集5页(100条)，可指定页数如 `python3 scripts/collector.py 3`。

按时间筛选（如最近7天）时，直接在代码中设置 cutoff 时间过滤。

## 配置

首次使用需配置 Cookie：

1. 浏览器登录 scys.com
2. F12 → Network → 任意请求 → 复制完整 Cookie 头
3. 编辑 `scripts/config.sh`，填入 `SCYS_COOKIE`

## 输出格式

每篇精华帖按以下格式输出：

```
1. 标题
   内容总结（最多300字，让用户能看懂帖子大概讲什么）
   📎 飞书原文: https://xxx.feishu.cn/wiki/xxx
```

**关键规则：**
- 内容总结取帖子正文前300字，清理HTML标签后纯文本输出
- **飞书原文链接**：从帖子内容中自动提取 feishu.cn / larksuite.com 链接，URL decode 处理编码链接，去掉 `?from=from_copylink` 等追踪参数
- 没有飞书链接的帖子不显示该行
- 按用户指定的时间范围过滤（如"最近3天"、"最近7天"）

## 日报整体结构

```
📌 生财有术精华日报 | 日期
最近X天共 N 篇精华帖
────────────────────────────────────────

1. 标题
   内容总结...
   📎 飞书原文: https://...

2. 标题
   内容总结...

...

────────────────────────────────────────
🤖 小聪自动采集整理
```

## 注意事项

- Cookie 有效期有限，过期需重新获取
- 采集频率建议不超过每10分钟一次
- 仅供个人学习使用
