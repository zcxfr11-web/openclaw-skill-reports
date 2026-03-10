# OpenClaw Skill Recommender - 定时任务配置

## 方式 1: 使用 crontab（推荐）

### 编辑 crontab
```bash
crontab -e
```

### 添加以下行（每小时执行一次）
```cron
# OpenClaw Skill Recommender - 每小时扫描一次
0 * * * * /Users/xzc/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh scan >> /Users/xzc/.openclaw/workspace/skill-recommender/logs/cron.log 2>&1

# 每小时发送飞书通知（可选）
5 * * * * /Users/xzc/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh notify >> /Users/xzc/.openclaw/workspace/skill-recommender/logs/cron.log 2>&1
```

### 说明
- `0 * * * *` - 每小时整点执行
- `5 * * * *` - 每小时第 5 分钟执行（扫描完成后）
- `>> .../cron.log 2>&1` - 将日志输出到文件

### 验证 crontab
```bash
crontab -l
```

## 方式 2: 使用 launchd（macOS 推荐）

### 创建 Launch Agent 配置文件

创建文件: `~/Library/LaunchAgents/com.openclaw.skill-recommender.plist`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openclaw.skill-recommender</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/Users/xzc/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh</string>
        <string>scan</string>
    </array>
    
    <key>StartInterval</key>
    <integer>3600</integer>
    
    <key>StandardOutPath</key>
    <string>/Users/xzc/.openclaw/workspace/skill-recommender/logs/launchd.log</string>
    
    <key>StandardErrorPath</key>
    <string>/Users/xzc/.openclaw/workspace/skill-recommender/logs/launchd-error.log</string>
    
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
```

### 加载 Launch Agent
```bash
# 加载
launchctl load ~/Library/LaunchAgents/com.openclaw.skill-recommender.plist

# 卸载（如需停止）
launchctl unload ~/Library/LaunchAgents/com.openclaw.skill-recommender.plist

# 查看状态
launchctl list | grep skill-recommender
```

## 方式 3: 手动触发（用于测试）

### 测试扫描
```bash
~/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh scan
```

### 测试通知
```bash
~/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh notify
```

### 测试完整流程
```bash
~/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh all
```

## 服务器启动

### 方式 1: 手动启动
```bash
~/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh serve
```

### 方式 2: 开机自启动（launchd）

创建文件: `~/Library/LaunchAgents/com.openclaw.skill-recommender.server.plist`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.openclaw.skill-recommender.server</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/xzc/.openclaw/workspace/skill-recommender/scripts/start_server.py</string>
    </array>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>/Users/xzc/.openclaw/workspace/skill-recommender/logs/server.log</string>
    
    <key>StandardErrorPath</key>
    <string>/Users/xzc/.openclaw/workspace/skill-recommender/logs/server-error.log</string>
</dict>
</plist>
```

加载:
```bash
launchctl load ~/Library/LaunchAgents/com.openclaw.skill-recommender.server.plist
```

## 监控和调试

### 查看日志
```bash
# 查看服务器日志
tail -f ~/.openclaw/workspace/skill-recommender/logs/server.log

# 查看扫描日志
ls -lt ~/.openclaw/workspace/skill-recommender/logs/scan_*.log | head -1 | xargs tail -f

# 查看系统状态
~/.openclaw/workspace/skill-recommender/scripts/skill-recommender.sh status
```

### 测试访问
```bash
# 本地访问
curl http://localhost:8765

# 浏览器访问
open http://localhost:8765
```

## 注意事项

1. **端口冲突**: 如果 8765 端口被占用，请修改 `start_server.py` 中的 PORT 配置
2. **权限问题**: 确保脚本有执行权限: `chmod +x ~/.openclaw/workspace/skill-recommender/scripts/*.sh`
3. **路径问题**: 所有脚本使用绝对路径，避免路径问题
4. **日志轮转**: 定期清理日志文件，避免占用过多空间
5. **网络访问**: 本地服务器默认只监听 localhost，如需远程访问请配置防火墙或使用内网穿透工具
