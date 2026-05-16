# scys_collector

生财有术精华帖采集技能，自动采集 [scys.com](https://scys.com) 的精华帖，整理成日报格式。

## 功能

- 自动采集生财有术精华帖
- 按时间范围过滤（最近3天、7天等）
- 自动提取帖子中的飞书原文链接
- 生成格式化日报：标题 + 内容总结 + 飞书原文链接

## 安装

将 `scys_collector` 文件夹复制到 OpenClaw 的 `skills/` 目录下。

## 配置

首次使用需配置 Cookie：

1. 浏览器登录 [scys.com](https://scys.com)
2. F12 → Network → 任意请求 → 复制完整 Cookie 头
3. 编辑 `scripts/config.sh`，填入 `SCYS_COOKIE`

```bash
export SCYS_COOKIE="你的Cookie值"
export SCYS_BASE_URL="https://scys.com"
```

> ⚠️ config.sh 包含个人认证信息，已在 .gitignore 中排除，请勿提交到公开仓库。

## 使用

```bash
# 默认采集5页(100条)
python3 scripts/collector.py

# 指定页数
python3 scripts/collector.py 3
```

或在 OpenClaw 中直接说：

- "生财日报"
- "给我看看最近7天生财有术的精华帖"

## 依赖

- Python 3.8+
- httpx

```bash
pip install httpx
```

## 输出格式

```
📌 生财有术精华日报 | 2026-05-16
最近7天共 12 篇精华帖
────────────────────────────────────────

1. 小团队如何建立AI native 公司？我的9点建议
   过去2年大量使用AI工具制作工作流，AI编程下放后组织价值更大...
   📎 飞书原文: https://xxx.feishu.cn/wiki/xxx

2. ...
```

## License

MIT
