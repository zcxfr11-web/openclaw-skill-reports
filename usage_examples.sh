#!/bin/bash
# OpenClaw Skill Recommender - 实际使用示例

echo "🎯 OpenClaw Skill Recommender - 实际使用示例"
echo "================================================"
echo ""

# 示例 1: 查看系统状态
echo "📋 示例 1: 查看系统状态"
echo "命令: ./scripts/skill-recommender.sh status"
echo "---"
./scripts/skill-recommender.sh status
echo ""
echo ""

# 示例 2: 执行扫描
echo "🔍 示例 2: 执行技能扫描（仅显示前5个）"
echo "命令: ./scripts/skill-recommender.sh scan"
echo "---"
echo "正在扫描..."
python3 scripts/skill_scanner.py 2>&1 | grep -A 5 "推荐技能列表"
echo ""
echo ""

# 示例 3: 查看生成的报告
echo "📄 示例 3: 查看生成的报告"
echo "命令: open reports/index.html"
echo "---"
if [ -f "reports/index.html" ]; then
    echo "✅ 报告已生成: reports/index.html"
    echo "📊 报告大小: $(du -h reports/index.html | cut -f1)"
    echo "📅 生成时间: $(stat -f "%Sm" -t "%Y-%m-%d %H:%M:%S" reports/index.html)"
else
    echo "❌ 报告未生成"
fi
echo ""
echo ""

# 示例 4: 查看飞书通知内容
echo "📱 示例 4: 查看飞书通知内容"
echo "命令: cat data/feishu_notification.txt"
echo "---"
if [ -f "data/feishu_notification.txt" ]; then
    cat data/feishu_notification.txt
else
    echo "⚠️  通知文件未生成（需要运行 notify 命令）"
fi
echo ""
echo ""

# 示例 5: 测试服务器（快速启动和停止）
echo "🌐 示例 5: 测试 HTTP 服务器"
echo "命令: ./scripts/skill-recommender.sh serve"
echo "---"
echo "启动服务器..."
./scripts/skill-recommender.sh serve > /dev/null 2>&1 &
SERVER_PID=$!
sleep 2

if curl -s http://localhost:8765 > /dev/null; then
    echo "✅ 服务器运行正常"
    echo "📍 访问地址: http://localhost:8765"
    echo "📄 页面标题: $(curl -s http://localhost:8765 | grep '<title>' | sed 's/<[^>]*>//g')"
else
    echo "❌ 服务器启动失败"
fi

# 停止服务器
./scripts/skill-recommender.sh stop > /dev/null 2>&1
echo ""
echo ""

# 示例 6: 查看日志
echo "📝 示例 6: 查看日志文件"
echo "命令: ls -lh logs/"
echo "---"
if [ -d "logs" ]; then
    ls -lh logs/ 2>/dev/null || echo "暂无日志文件"
else
    echo "日志目录不存在"
fi
echo ""
echo ""

echo "✨ 示例演示完成！"
echo ""
echo "💡 更多信息请查看:"
echo "   - README.md: 项目说明"
echo "   - docs/README.md: 详细使用文档"
echo "   - docs/CRON_SETUP.md: 定时任务配置"
echo "   - FINAL_REPORT.md: 项目完成报告"
