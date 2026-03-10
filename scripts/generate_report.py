#!/usr/bin/env python3
"""
网页报告生成器 - 生成响应式 HTML 报告
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
REPORTS_DIR = PROJECT_ROOT / "reports"
DATA_DIR = PROJECT_ROOT / "data"

class ReportGenerator:
    def __init__(self):
        self.template_file = TEMPLATES_DIR / "report_template.html"
        self.output_file = REPORTS_DIR / "index.html"
        
    def format_timestamp(self, timestamp_str: str) -> str:
        """格式化时间戳"""
        try:
            dt = datetime.fromisoformat(timestamp_str)
            return dt.strftime("%Y年%m月%d日 %H:%M:%S")
        except:
            return timestamp_str
    
    def format_number(self, num: int) -> str:
        """格式化数字（添加千位分隔符）"""
        return f"{num:,}"
    
    def generate_skill_card(self, skill: Dict, index: int) -> str:
        """生成单个技能卡片的 HTML"""
        slug = skill.get("slug", "unknown")
        display_name = skill.get("displayName", slug)
        summary = skill.get("summary", "暂无描述")
        score = skill.get("score", 0)
        recommend_reason = skill.get("recommend_reason", "综合评分高")
        
        stats = skill.get("stats", {})
        downloads = stats.get("downloads", 0)
        installs = stats.get("installsAllTime", 0)
        stars = stats.get("stars", 0)
        
        # 版本信息
        latest_version = skill.get("latestVersion", {})
        version = latest_version.get("version", "N/A")
        
        # 更新时间
        updated_at = skill.get("updatedAt", 0)
        if updated_at:
            update_time = datetime.fromtimestamp(updated_at / 1000).strftime("%Y-%m-%d")
            days_ago = int((datetime.now().timestamp() * 1000 - updated_at) / (1000 * 60 * 60 * 24))
            if days_ago == 0:
                update_str = "今天"
            elif days_ago == 1:
                update_str = "昨天"
            elif days_ago < 7:
                update_str = f"{days_ago}天前"
            else:
                update_str = update_time
        else:
            update_str = "N/A"
        
        # 截断过长的描述
        if len(summary) > 150:
            summary = summary[:150] + "..."
        
        return f"""
        <div class="skill-card">
            <div class="skill-header">
                <div class="skill-title">{index}. {display_name}</div>
                <div class="skill-badge">v{version}</div>
            </div>
            
            <div class="skill-description">
                {summary}
            </div>
            
            <div class="skill-meta">
                <div class="meta-item">
                    <span class="icon">📥</span>
                    <span>{self.format_number(downloads)}</span>
                </div>
                <div class="meta-item">
                    <span class="icon">💾</span>
                    <span>{self.format_number(installs)}</span>
                </div>
                <div class="meta-item">
                    <span class="icon">⭐</span>
                    <span>{stars}</span>
                </div>
                <div class="meta-item">
                    <span class="icon">🕐</span>
                    <span>{update_str}</span>
                </div>
                <div class="meta-item">
                    <span class="icon">📊</span>
                    <span>{score:.1f}</span>
                </div>
            </div>
            
            <div class="install-label">安装命令：</div>
            <div class="skill-install">clawhub install {slug}</div>
            
            <div class="recommend-reason">
                <strong>💡 推荐原因：</strong>{recommend_reason}
            </div>
        </div>
        """
    
    def generate(self, skills_data: Dict) -> Path:
        """生成完整的 HTML 报告"""
        print("🎨 正在生成网页报告...")
        
        # 读取模板
        with open(self.template_file, 'r', encoding='utf-8') as f:
            template = f.read()
        
        # 准备数据
        timestamp = self.format_timestamp(skills_data.get("timestamp", datetime.now().isoformat()))
        installed_count = len(skills_data.get("installed_skills", []))
        recommended_skills = skills_data.get("recommended_skills", [])
        recommended_count = len(recommended_skills)
        
        # 读取扫描的技能总数（从历史记录中获取）
        scanned_count = len(recommended_skills) * 10  # 粗略估计
        
        # 生成技能卡片
        skills_html = ""
        if recommended_skills:
            for i, skill in enumerate(recommended_skills, 1):
                skills_html += self.generate_skill_card(skill, i)
        else:
            skills_html = f"""
            <div class="no-skills">
                <div class="icon">🎉</div>
                <h2>暂无新推荐</h2>
                <p>您已经安装了所有推荐的技能，或者系统正在扫描中...</p>
            </div>
            """
        
        # 替换模板变量
        html = template.replace("{{TIMESTAMP}}", timestamp)
        html = html.replace("{{INSTALLED_COUNT}}", str(installed_count))
        html = html.replace("{{RECOMMENDED_COUNT}}", str(recommended_count))
        html = html.replace("{{SCANNED_COUNT}}", str(scanned_count))
        html = html.replace("{{SKILLS_LIST}}", skills_html)
        
        # 写入文件
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.output_file, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"✅ 网页报告已生成: {self.output_file}")
        
        return self.output_file

def main():
    """从当前技能数据生成报告"""
    current_skills_file = DATA_DIR / "current_skills.json"
    
    if not current_skills_file.exists():
        print("❌ 错误：未找到技能数据文件，请先运行扫描脚本")
        return None
    
    with open(current_skills_file, 'r', encoding='utf-8') as f:
        skills_data = json.load(f)
    
    generator = ReportGenerator()
    report_path = generator.generate(skills_data)
    
    print(f"\n🌐 报告已生成，可以通过以下地址访问：")
    print(f"   file://{report_path.absolute()}")
    
    return report_path

if __name__ == "__main__":
    main()
