#!/usr/bin/env python3
"""
飞书通知发送器 - 发送技能推荐报告链接到飞书
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"

class FeishuNotifier:
    def __init__(self):
        self.current_skills_file = DATA_DIR / "current_skills.json"
    
    def get_report_url(self) -> str:
        """获取报告访问 URL"""
        # 这里需要根据实际部署情况配置
        # 选项 1: 本地服务器
        # return "http://localhost:8765"
        
        # 选项 2: 如果有公网 IP 或域名
        # return "http://your-domain.com:8765"
        
        # 选项 3: 使用 ngrok 等内网穿透工具
        # return "http://your-ngrok-url.ngrok.io"
        
        # 默认：返回本地地址（仅本地访问）
        return "http://localhost:8765"
    
    def send_notification(self, recommended_count: int):
        """发送飞书通知"""
        print("📱 正在发送飞书通知...")
        
        # 读取技能数据
        with open(self.current_skills_file, 'r', encoding='utf-8') as f:
            skills_data = json.load(f)
        
        # 构建消息
        report_url = self.get_report_url()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        message = f"""🧭 OpenClaw 技能推荐报告

📊 扫描时间: {timestamp}
✨ 发现 {recommended_count} 个推荐技能
📦 已安装: {len(skills_data.get('installed_skills', []))} 个

🌐 查看完整报告:
{report_url}

💡 提示: 点击链接在浏览器中查看详细信息"""

        # 使用 openclaw 的 message 工具发送
        # 这里假设通过飞书私聊发送
        try:
            # 方法 1: 如果有 openclaw CLI 工具
            # subprocess.run(["openclaw", "message", "send", "--to", "nathaniel", message], check=True)
            
            # 方法 2: 直接输出到文件，由主 agent 发送
            notification_file = DATA_DIR / "feishu_notification.txt"
            with open(notification_file, 'w', encoding='utf-8') as f:
                f.write(message)
            
            print(f"✅ 飞书通知内容已生成: {notification_file}")
            print(f"📝 消息内容:\n{message}\n")
            
            return True
            
        except Exception as e:
            print(f"❌ 发送飞书通知失败: {e}", file=sys.stderr)
            return False

def main():
    """主函数"""
    notifier = FeishuNotifier()
    
    # 读取当前技能数据
    if not notifier.current_skills_file.exists():
        print("❌ 错误：未找到技能数据文件，请先运行扫描脚本")
        return False
    
    with open(notifier.current_skills_file, 'r', encoding='utf-8') as f:
        skills_data = json.load(f)
    
    recommended_count = len(skills_data.get("recommended_skills", []))
    
    # 发送通知
    success = notifier.send_notification(recommended_count)
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
