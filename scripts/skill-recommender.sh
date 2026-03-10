#!/bin/bash
# OpenClaw Skill Recommender - 一键启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$PROJECT_DIR/logs"
PID_DIR="$PROJECT_DIR/pids"

# 创建必要的目录
mkdir -p "$LOG_DIR" "$PID_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 帮助信息
show_help() {
    echo "OpenClaw Skill Recommender - 技能推荐系统"
    echo ""
    echo "用法: $0 <命令> [选项]"
    echo ""
    echo "命令:"
    echo "  scan        扫描技能并生成报告"
    echo "  serve       启动 HTTP 服务器"
    echo "  notify      发送飞书通知"
    echo "  all         执行完整流程（扫描 + 报告 + 通知）"
    echo "  status      查看系统状态"
    echo "  logs        查看日志"
    echo "  stop        停止所有服务"
    echo "  help        显示帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 scan     # 扫描技能"
    echo "  $0 serve    # 启动服务器"
    echo "  $0 all      # 执行完整流程"
}

# 扫描技能
do_scan() {
    echo -e "${GREEN}🔍 开始扫描技能...${NC}"
    python3 "$SCRIPT_DIR/skill_scanner.py" 2>&1 | tee "$LOG_DIR/scan_$(date +%Y%m%d_%H%M%S).log"
    
    echo -e "${GREEN}🎨 生成报告...${NC}"
    python3 "$SCRIPT_DIR/generate_report.py" 2>&1 | tee -a "$LOG_DIR/scan_$(date +%Y%m%d_%H%M%S).log"
    
    echo -e "${GREEN}✅ 扫描完成！${NC}"
}

# 启动服务器
do_serve() {
    echo -e "${GREEN}🌐 启动 HTTP 服务器...${NC}"
    
    # 检查是否已经在运行
    if [ -f "$PID_DIR/server.pid" ]; then
        PID=$(cat "$PID_DIR/server.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo -e "${YELLOW}⚠️  服务器已在运行 (PID: $PID)${NC}"
            return
        fi
    fi
    
    # 后台启动服务器
    nohup python3 "$SCRIPT_DIR/start_server.py" > "$LOG_DIR/server.log" 2>&1 &
    PID=$!
    echo $PID > "$PID_DIR/server.pid"
    
    sleep 2
    
    if ps -p $PID > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 服务器启动成功 (PID: $PID)${NC}"
        echo -e "${GREEN}📍 访问地址: http://localhost:8765${NC}"
    else
        echo -e "${RED}❌ 服务器启动失败${NC}"
        cat "$LOG_DIR/server.log"
    fi
}

# 发送通知
do_notify() {
    echo -e "${GREEN}📱 发送飞书通知...${NC}"
    python3 "$SCRIPT_DIR/send_feishu.py"
}

# 执行完整流程
do_all() {
    do_scan
    echo ""
    do_notify
    echo ""
    
    # 如果服务器未启动，询问是否启动
    if [ ! -f "$PID_DIR/server.pid" ] || ! ps -p $(cat "$PID_DIR/server.pid") > /dev/null 2>&1; then
        echo -e "${YELLOW}是否启动 HTTP 服务器？ (y/n)${NC}"
        read -r response
        if [[ "$response" =~ ^[Yy]$ ]]; then
            do_serve
        fi
    fi
}

# 查看状态
do_status() {
    echo -e "${GREEN}📊 系统状态${NC}"
    echo ""
    
    # 检查服务器
    if [ -f "$PID_DIR/server.pid" ]; then
        PID=$(cat "$PID_DIR/server.pid")
        if ps -p $PID > /dev/null 2>&1; then
            echo -e "HTTP 服务器: ${GREEN}运行中 (PID: $PID)${NC}"
        else
            echo -e "HTTP 服务器: ${RED}已停止${NC}"
        fi
    else
        echo -e "HTTP 服务器: ${RED}未启动${NC}"
    fi
    
    # 检查报告
    REPORT_FILE="$PROJECT_DIR/reports/index.html"
    if [ -f "$REPORT_FILE" ]; then
        LAST_MOD=$(stat -f "%Sm" -t "%Y-%m-%d %H:%M:%S" "$REPORT_FILE")
        echo -e "最新报告: ${GREEN}$LAST_MOD${NC}"
    else
        echo -e "最新报告: ${RED}未生成${NC}"
    fi
    
    # 检查数据
    DATA_FILE="$PROJECT_DIR/data/current_skills.json"
    if [ -f "$DATA_FILE" ]; then
        LAST_SCAN=$(stat -f "%Sm" -t "%Y-%m-%d %H:%M:%S" "$DATA_FILE")
        echo -e "最后扫描: ${GREEN}$LAST_SCAN${NC}"
    else
        echo -e "最后扫描: ${RED}未扫描${NC}"
    fi
}

# 查看日志
do_logs() {
    if [ -f "$LOG_DIR/server.log" ]; then
        echo -e "${GREEN}📋 服务器日志 (最后 20 行):${NC}"
        tail -20 "$LOG_DIR/server.log"
    else
        echo -e "${YELLOW}暂无日志${NC}"
    fi
}

# 停止服务
do_stop() {
    echo -e "${YELLOW}🛑 停止服务...${NC}"
    
    if [ -f "$PID_DIR/server.pid" ]; then
        PID=$(cat "$PID_DIR/server.pid")
        if ps -p $PID > /dev/null 2>&1; then
            kill $PID
            echo -e "${GREEN}✅ HTTP 服务器已停止${NC}"
        fi
        rm -f "$PID_DIR/server.pid"
    else
        echo -e "${YELLOW}⚠️  没有运行中的服务${NC}"
    fi
}

# 主逻辑
case "${1:-help}" in
    scan)
        do_scan
        ;;
    serve)
        do_serve
        ;;
    notify)
        do_notify
        ;;
    all)
        do_all
        ;;
    status)
        do_status
        ;;
    logs)
        do_logs
        ;;
    stop)
        do_stop
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo -e "${RED}❌ 未知命令: $1${NC}"
        show_help
        exit 1
        ;;
esac
