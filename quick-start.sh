#!/bin/bash
# OpenClaw Skill Recommender - 快速启动脚本

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "🚀 OpenClaw Skill Recommender - 快速启动"
echo "=========================================="
echo ""

# 1. 测试系统
echo "📋 步骤 1/5: 测试系统..."
python3 scripts/test_system.py
echo ""

# 2. 执行扫描
echo "🔍 步骤 2/5: 扫描技能..."
./scripts/skill-recommender.sh scan
echo ""

# 3. 生成报告
echo "🎨 步骤 3/5: 生成报告..."
python3 scripts/generate_report.py
echo ""

# 4. 启动服务器
echo "🌐 步骤 4/5: 启动服务器..."
./scripts/skill-recommender.sh serve
echo ""

# 5. 发送通知
echo "📱 步骤 5/5: 发送飞书通知..."
./scripts/skill-recommender.sh notify
echo ""

echo "✨ 完成！"
echo ""
echo "📍 访问报告: http://localhost:8765"
echo "📁 报告文件: file://$PROJECT_DIR/reports/index.html"
echo ""
echo "💡 提示:"
echo "   - 按 Ctrl+C 停止服务器"
echo "   - 运行 './scripts/skill-recommender.sh help' 查看更多命令"
echo "   - 查看 docs/README.md 了解详细配置"
