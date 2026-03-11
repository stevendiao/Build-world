# Twitter KOL Monitoring Agent

自动监控指定 Twitter KOL，定时采集推文内容和互动数据，存储到 Supabase。

## 功能

- 管理 KOL 监控列表（添加/移除/查看）
- 定时拉取 KOL 最新推文（文本、点赞、转发、评论、引用、展示量）
- 同步 KOL 个人资料变动（粉丝数、简介等）
- 支持单次拉取或持续轮询模式

## 快速开始

### 1. 准备环境

```bash
cd twitter-kol-agent
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

### 2. 配置

复制 `.env.example` 为 `.env` 并填入：

- **TWITTER_BEARER_TOKEN** – 在 [Twitter Developer Portal](https://developer.twitter.com/) 创建项目获取
- **SUPABASE_URL / SUPABASE_KEY** – 在 [Supabase](https://supabase.com/) 创建项目后获取

### 3. 初始化数据库

在 Supabase SQL Editor 中运行 `schema.sql`。

### 4. 使用

```bash
# 添加 KOL
kol-agent add elonmusk
kol-agent add VitalikButerin

# 查看监控列表
kol-agent list

# 手动拉取一次
kol-agent fetch

# 持续监控（默认每 30 分钟）
kol-agent run
```

## 项目结构

```
src/
├── cli.py             # CLI 入口
├── agent.py           # 核心调度逻辑
├── twitter_client.py  # Twitter API 封装
├── storage.py         # Supabase 存储层
└── config.py          # 环境变量配置
```

## 配置项

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| `TWITTER_BEARER_TOKEN` | Twitter API Bearer Token | 必填 |
| `SUPABASE_URL` | Supabase 项目 URL | 必填 |
| `SUPABASE_KEY` | Supabase service_role Key | 必填 |
| `POLL_INTERVAL_MINUTES` | 轮询间隔（分钟） | 30 |
