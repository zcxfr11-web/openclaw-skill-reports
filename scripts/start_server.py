#!/usr/bin/env python3
"""
简单的 HTTP 服务器 - 用于提供静态网页报告
"""

import http.server
import socketserver
from pathlib import Path

# 配置
PORT = 8765
REPORTS_DIR = Path(__file__).parent.parent / "reports"

class ReportHandler(http.server.SimpleHTTPRequestHandler):
    """自定义处理器，将根目录映射到 reports 目录"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPORTS_DIR), **kwargs)
    
    def end_headers(self):
        # 添加 CORS 头，允许跨域访问
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

def main():
    """启动服务器"""
    try:
        with socketserver.TCPServer(("", PORT), ReportHandler) as httpd:
            print(f"🌐 服务器启动成功！")
            print(f"📍 访问地址: http://localhost:{PORT}")
            print(f"📁 服务目录: {REPORTS_DIR}")
            print(f"\n💡 按 Ctrl+C 停止服务器")
            
            # 保持服务器运行
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n\n👋 服务器已停止")
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"❌ 错误：端口 {PORT} 已被占用")
            print(f"💡 提示：请先停止占用该端口的服务，或修改脚本中的 PORT 配置")
        else:
            raise

if __name__ == "__main__":
    main()
