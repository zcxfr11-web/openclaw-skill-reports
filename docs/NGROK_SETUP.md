ngrok 配置指南

## 注册 ngrok 账户

1. **访问注册页面**
   访问 https://ngrok.com/signup 注册账户

2. **获取 authtoken**
   - 登录后访问 https://dashboard.ngrok.com/get-started/your-authtoken
   - 复制 authtoken

3. **配置 authtoken**
   ```bash
   ngrok config add-authtoken YOUR_AUTH_TOKEN
   ```

## 使用方法

### 1. 临时使用（推荐测试）
```bash
# 启动隧道
ngrok http 8765

# 复制显示的公网地址，如：
# https://abc123.ngrok-free.app
```

### 2. 永久配置
```bash
# 使用自定义域名（如果有）
ngrok http 8765 --subdomain your-subdomain

# 或者创建配置文件
# ~/.ngrok2/ngrok.yml
authtoken: YOUR_AUTH_TOKEN
tunnels:
  skill-report:
    proto: http
    addr: 8765
    subdomain: your-subdomain
```

### 3. 在 Python 中获取公网地址
修改 send_feishu.py 中的 get_report_url() 方法：

```python
def get_report_url(self) -> str:
    """获取报告访问 URL"""
    # 检查 ngrok 隧道是否运行
    try:
        result = subprocess.run(
            ["curl", "-s", "http://localhost:4040/api/tunnels"],
            capture_output=True,
            text=True,
            timeout=5
        )
        data = json.loads(result.stdout)
        if "tunnels" in data and len(data["tunnels"]) > 0:
            # 找到 HTTP 隧道
            tunnel = next(t for t in data["tunnels"] if t["proto"] == "http")
            public_url = tunnel["public_url"]
            print(f"🌐 使用公网地址: {public_url}")
            return public_url
    except:
        pass
    
    # 回退到本地地址
    return "http://localhost:8765"
```

## 部署脚本

创建 `scripts/deploy_ngrok.py`：

```python
#!/usr/bin/env python3
"""
ngrok 部署脚本
"""

import subprocess
import sys
import time
from pathlib import Path

def start_ngrok():
    """启动 ngrok 隧道"""
    try:
        # 启动隧道
        result = subprocess.run(
            ["ngrok", "http", "8765"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # 解析获取公网地址
        if "ngrok.io" in result.stdout:
            # 提取公网地址
            lines = result.stdout.split('\n')
            for line in lines:
                if "Forwarding" in line:
                    url = line.split()[-1]
                    print(f"🌐 公网地址: {url}")
                    return url
        
        print("❌ 无法获取 ngrok 地址")
        return None
        
    except Exception as e:
        print(f"❌ 启动 ngrok 失败: {e}")
        return None

if __name__ == "__main__":
    start_ngrok()
```

## 使用步骤

1. 注册 ngrok 账户
2. 获取 authtoken
3. 运行 `ngrok http 8765`
4. 复制显示的公网地址
5. 修改 send_feishu.py 使用公网地址
6. 重新发送通知

## 注意事项

- ngrok 免费版每次启动地址都会变
- 免费版有限制（带宽、并发连接等）
- 生产环境建议使用付费版或自定义域名
- 隧道需要一直运行，否则访问会中断