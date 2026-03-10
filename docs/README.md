# OpenClaw Skill Recommender - 使用文档

## 📖 项目简介

OpenClaw Skill Recommender 是一个自动化的技能推荐系统，能够：
- 🔍 定期扫描 ClawHub 和其他来源的 OpenClaw 技能
- 📊 根据下载量、安装量、星标、更新时间等多维度评分
- 🎯 智能筛选和去重，避免重复推荐
- 🌐 生成美观的响应式网页报告
- 📱 通过飞书推送通知和报告链接
- ⏰ 支持定时任务自动化运行

## 🚀 快速开始

### 1. 测试扫描

```bash
# 执行一次完整扫描
cd ~/.openclaw/workspace/skill-recommender
./scripts/skill-recommender.sh scan
```

### 2. 查看报告

```bash
# 方式 1: 直接打开文件
open reports/index.html

# 方式 2: 启动 HTTP 服务器
./scripts/skill-recommender.sh serve
# 然后访问 http://localhost:8765
```

### 3. 发送通知

```bash
# 发送飞书通知
./scripts/skill-recommender.sh notify
```

### 4. 完整流程

```bash
# 执行扫描 + 生成报告 + 发送通知
./scripts/skill-recommender.sh all
```

## 📁 项目结构

```
skill-recommender/
├── scripts/              # 脚本目录
│   ├── skill_scanner.py         # 技能扫描脚本
│   ├── generate_report.py       # 报告生成脚本
│   ├── start_server.py          # HTTP 服务器
│   ├── send_feishu.py           # 飞书通知
│   ├── run_scan.py              # 主运行脚本
│   └── skill-recommender.sh     # 管理脚本（推荐使用）
├── templates/            # 模板目录
│   └── report_template.html     # 报告 HTML 模板
├── data/                 # 数据目录
│   ├── current_skills.json      # 当前技能数据
│   └── scan_history.json        # 扫描历史记录
├── reports/              # 报告目录
│   └── index.html               # 生成的报告
├── logs/                 # 日志目录（自动创建）
│   ├── server.log               # 服务器日志
│   └── scan_YYYYMMDD_HHMMSS.log # 扫描日志
├── pids/                 # PID 文件目录（自动创建）
└── docs/                 # 文档目录
    ├── README.md                # 本文档
    └── CRON_SETUP.md            # 定时任务配置
```

## ⚙️ 配置说明

### 修改服务器端口

编辑 `scripts/start_server.py`：

```python
PORT = 8765  # 修改为你需要的端口
```

### 修改推荐数量

编辑 `scripts/skill_scanner.py`：

```python
recommended = scanner.scan(limit=25)  # 修改为你需要的数量
```

### 修改筛选标准

编辑 `scripts/skill_scanner.py` 中的 `calculate_score` 方法：

```python
def calculate_score(self, skill: Dict) -> float:
    # 调整权重
    downloads_score = min(downloads / 1000, 10) * 0.3  # 下载量权重 30%
    installs_score = min(installs / 100, 10) * 0.3     # 安装量权重 30%
    stars_score = min(stars / 10, 10) * 0.2            # 星标权重 20%
    freshness_score = max(10 - days_ago / 30, 0) * 0.2 # 新鲜度权重 20%
```

### 配置飞书通知

编辑 `scripts/send_feishu.py`：

```python
def get_report_url(self) -> str:
    # 根据实际部署情况修改
    # return "http://your-domain.com:8765"
    return "http://localhost:8765"
```

## 🔧 管理命令

### 查看系统状态

```bash
./scripts/skill-recommender.sh status
```

### 查看日志

```bash
./scripts/skill-recommender.sh logs
```

### 停止服务

```bash
./scripts/skill-recommender.sh stop
```

### 显示帮助

```bash
./scripts/skill-recommender.sh help
```

## ⏰ 定时任务设置

详细配置请参考 [CRON_SETUP.md](./CRON_SETUP.md)

### 快速配置（crontab）

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每小时执行一次）
0 * * * * /Users/xzc/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh scan >> /Users/xzc/.openclaw/workspace/skill-recommender/logs/cron.log 2>&1
```

## 🌐 远程访问配置

### 方式 1: 修改服务器监听地址

编辑 `scripts/start_server.py`：

```python
# 修改前（仅本地访问）
with socketserver.TCPServer(("", PORT), ReportHandler) as httpd:

# 修改后（允许远程访问）
with socketserver.TCPServer(("0.0.0.0", PORT), ReportHandler) as httpd:
```

⚠️ **注意**: 允许远程访问前，请确保：
- 配置了防火墙规则
- 使用 HTTPS（推荐）
- 设置了访问认证（可选）

### 方式 2: 使用内网穿透（推荐）

使用 ngrok、frp 等工具将本地服务映射到公网：

```bash
# 使用 ngrok
ngrok http 8765

# 或使用 frp
frpc -c frpc.ini
```

然后在 `send_feishu.py` 中配置公网地址。

## 🛡️ 安全原则

1. **只读操作**: 系统只扫描和推荐技能，不自动安装
2. **本地优先**: 默认只监听 localhost，避免暴露到公网
3. **权限最小化**: 脚本使用普通用户权限运行
4. **日志记录**: 所有操作都有日志记录
5. **历史去重**: 避免重复推荐相同技能

## 📊 报告说明

### 报告内容

- **统计概览**: 已安装技能数、本次推荐数、扫描总数
- **技能卡片**: 
  - 技能名称和版本
  - 详细描述
  - 统计数据（下载量、安装量、星标、更新时间）
  - 安装命令
  - 推荐原因
  - 综合评分

### 推荐原因

系统会根据以下因素生成推荐原因：
- 高下载量（> 500）
- 高安装量（> 50）
- 高星标（> 5）
- 最近更新（7 天内）
- 较新技能（30 天内）
- 综合评分高（默认）

### 评分算法

综合评分 = 下载量得分 × 30% + 安装量得分 × 30% + 星标得分 × 20% + 新鲜度得分 × 20%

## 🐛 故障排查

### 扫描失败

```bash
# 检查 clawhub 命令
which clawhub
clawhub --version

# 查看详细日志
cat ~/.openclaw/workspace/skill-recommender/logs/scan_*.log
```

### 服务器无法启动

```bash
# 检查端口是否被占用
lsof -i :8765

# 查看错误日志
cat ~/.openclaw/workspace/skill-recommender/logs/server-error.log
```

### 飞书通知失败

```bash
# 检查通知内容
cat ~/.openclaw/workspace/skill-recommender/data/feishu_notification.txt

# 手动测试
./scripts/skill-recommender.sh notify
```

## 📝 开发说明

### 添加新的技能来源

编辑 `scripts/skill_scanner.py`，在 `scan` 方法中添加新的获取逻辑：

```python
def scan(self, limit: int = 25) -> List[Dict]:
    # ...
    
    # 从 GitHub 获取（示例）
    github_skills = self.fetch_skills_from_github()
    all_skills.extend(github_skills)
    
    # 从 npm 获取（示例）
    npm_skills = self.fetch_skills_from_npm()
    all_skills.extend(npm_skills)
    
    # ...
```

### 自定义报告模板

编辑 `templates/report_template.html`，支持以下占位符：
- `{{TIMESTAMP}}` - 生成时间
- `{{INSTALLED_COUNT}}` - 已安装技能数
- `{{RECOMMENDED_COUNT}}` - 推荐技能数
- `{{SCANNED_COUNT}}` - 扫描总数
- `{{SKILLS_LIST}}` - 技能卡片 HTML

## 📞 支持

如有问题或建议，请联系：
- 项目路径: `~/.openclaw/workspace/skill-recommender`
- 日志路径: `~/.openclaw/workspace/skill-recommender/logs/`

## 📜 更新日志

### v1.0.0 (2026-03-10)
- ✨ 初始版本发布
- 🔍 支持 ClawHub 技能扫描
- 📊 智能评分和筛选
- 🌐 响应式网页报告
- 📱 飞书通知支持
- ⏰ 定时任务支持
- 🛡️ 完善的安全机制
