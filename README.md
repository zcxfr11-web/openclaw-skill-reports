# OpenClaw Skill Recommender

> 🧭 自动化技能推荐系统 - 收集和筛选全网好用的 OpenClaw skill

## ✨ 特性

- 🔍 **智能扫描** - 自动从 ClawHub 等来源扫描技能
- 📊 **多维评分** - 综合下载量、安装量、星标、更新时间等维度
- 🎯 **智能去重** - 避免重复推荐已安装或最近推荐过的技能
- 🌐 **美观报告** - 生成响应式网页，支持手机端访问
- 📱 **飞书通知** - 自动推送报告链接到飞书
- ⏰ **定时任务** - 支持每小时自动扫描和推送
- 🛡️ **安全可靠** - 只读操作，不自动安装任何技能

## 🚀 快速开始

### 1. 执行扫描

```bash
cd ~/.openclaw/workspace/skill-recommender
./scripts/skill-recommender.sh scan
```

### 2. 查看报告

```bash
# 启动服务器
./scripts/skill-recommender.sh serve

# 访问报告
open http://localhost:8765
```

### 3. 发送通知

```bash
./scripts/skill-recommender.sh notify
```

### 4. 完整流程

```bash
./scripts/skill-recommender.sh all
```

## 📖 详细文档

- [使用文档](./docs/README.md) - 完整的使用指南
- [定时任务配置](./docs/CRON_SETUP.md) - crontab 和 launchd 配置

## 📁 项目结构

```
skill-recommender/
├── scripts/          # 核心脚本
│   ├── skill_scanner.py      # 技能扫描
│   ├── generate_report.py    # 报告生成
│   ├── start_server.py       # HTTP 服务器
│   ├── send_feishu.py        # 飞书通知
│   └── skill-recommender.sh  # 管理脚本
├── templates/        # 报告模板
├── data/            # 数据存储
├── reports/         # 生成的报告
├── logs/            # 日志文件
└── docs/            # 文档
```

## ⚙️ 管理命令

```bash
# 查看状态
./scripts/skill-recommender.sh status

# 查看日志
./scripts/skill-recommender.sh logs

# 停止服务
./scripts/skill-recommender.sh stop

# 显示帮助
./scripts/skill-recommender.sh help
```

## ⏰ 定时任务

### 使用 crontab（推荐）

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每小时执行一次）
0 * * * * /Users/xzc/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh scan >> /Users/xzc/.openclaw/workspace/skill-recommender/logs/cron.log 2>&1
```

## 🌐 远程访问

### 使用内网穿透（推荐）

```bash
# 安装 ngrok
brew install ngrok

# 启动穿透
ngrok http 8765
```

然后在 `scripts/send_feishu.py` 中配置公网地址。

## 🛡️ 安全原则

- ✅ 只扫描和推荐，不自动安装
- ✅ 默认只监听 localhost
- ✅ 完整的日志记录
- ✅ 历史去重机制

## 📊 评分算法

```
综合评分 = 下载量得分 × 30% 
         + 安装量得分 × 30% 
         + 星标得分 × 20% 
         + 新鲜度得分 × 20%
```

## 🐛 故障排查

### 端口被占用

```bash
# 查看端口占用
lsof -i :8765

# 修改端口（编辑 scripts/start_server.py）
PORT = 8766
```

### 查看日志

```bash
# 服务器日志
tail -f logs/server.log

# 扫描日志
ls -lt logs/scan_*.log | head -1 | xargs tail -f
```

## 📝 开发计划

- [ ] 支持更多技能来源（GitHub、npm）
- [ ] 添加技能分类和标签筛选
- [ ] 支持用户自定义评分权重
- [ ] 添加技能对比功能
- [ ] 支持导出为 PDF/Markdown

## 📜 更新日志

### v1.0.0 (2026-03-10)
- ✨ 初始版本发布
- 🔍 支持 ClawHub 技能扫描
- 📊 智能评分和筛选
- 🌐 响应式网页报告
- 📱 飞书通知支持
- ⏰ 定时任务支持

## 📞 支持

- 项目路径: `~/.openclaw/workspace/skill-recommender`
- 日志路径: `~/.openclaw/workspace/skill-recommender/logs/`
- 配置文件: `~/.openclaw/workspace/skill-recommender/data/`

---

Made with ❤️ for Nathaniel by xie
