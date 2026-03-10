#!/usr/bin/env python3
"""
主运行脚本 - 整合扫描和报告生成
"""

import sys
from pathlib import Path

# 添加脚本目录到路径
SCRIPTS_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS_DIR))

from skill_scanner import SkillScanner
from generate_report import ReportGenerator

def main():
    """执行完整的扫描和报告生成流程"""
    # 1. 扫描技能
    scanner = SkillScanner()
    recommended = scanner.scan(limit=25)
    
    # 2. 生成报告
    generator = ReportGenerator()
    report_path = generator.generate({
        "timestamp": scanner.current_report_file.parent.name,
        "installed_skills": list(scanner.installed_skills),
        "recommended_skills": recommended
    })
    
    print(f"\n✨ 完成！报告路径: {report_path}")
    return report_path

if __name__ == "__main__":
    main()
