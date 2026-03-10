#!/usr/bin/env python3
"""
OpenClaw Skill Scanner - 收集和筛选全网好用的技能
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import hashlib

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"

class SkillScanner:
    def __init__(self):
        self.installed_skills = set()
        self.discovered_skills = []
        self.history_file = DATA_DIR / "scan_history.json"
        self.current_report_file = DATA_DIR / "current_skills.json"
        
    def get_installed_skills(self) -> set:
        """获取已安装的技能列表"""
        try:
            result = subprocess.run(
                ["clawhub", "list", "--json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            data = json.loads(result.stdout)
            # 从 lockfile 中提取技能名称
            installed = set()
            if "skills" in data:
                for skill in data["skills"]:
                    installed.add(skill.get("slug", ""))
            return installed
        except Exception as e:
            print(f"⚠️  获取已安装技能失败: {e}", file=sys.stderr)
            # 如果 JSON 解析失败，尝试从文本输出中提取
            try:
                result = subprocess.run(
                    ["clawhub", "list"],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                # 从文本中提取技能名称（每行第一个单词）
                installed = set()
                for line in result.stdout.strip().split('\n'):
                    if line and not line.startswith(' '):
                        parts = line.split()
                        if parts:
                            installed.add(parts[0])
                return installed
            except:
                return set()
    
    def fetch_skills_from_clawhub(self, sort_by: str = "newest", limit: int = 200) -> List[Dict]:
        """从 ClawHub 获取技能列表"""
        print(f"🔍 正在从 ClawHub 获取技能（排序: {sort_by}, 限制: {limit}）...")

        try:
            result = subprocess.run(
                ["clawhub", "explore", "--json", f"--limit={limit}", f"--sort={sort_by}"],
                capture_output=True,
                text=True,
                timeout=60
            )

            # 检查是否有错误输出
            if result.stderr:
                print(f"⚠️  警告: {result.stderr}", file=sys.stderr)

            # 尝试解析 JSON
            try:
                data = json.loads(result.stdout)
                if "items" in data:
                    print(f"✅ 成功获取 {len(data['items'])} 个技能")
                    return data["items"]
                else:
                    print(f"⚠️  响应中没有 'items' 字段", file=sys.stderr)
                    return []
            except json.JSONDecodeError as e:
                print(f"⚠️  JSON 解析失败: {e}", file=sys.stderr)
                print(f"⚠️  原始输出: {result.stdout[:200]}...", file=sys.stderr)
                return []

        except subprocess.TimeoutExpired:
            print(f"⚠️  获取技能超时", file=sys.stderr)
            return []
        except Exception as e:
            print(f"⚠️  获取技能失败: {e}", file=sys.stderr)
            return []
    
    def calculate_score(self, skill: Dict) -> float:
        """计算技能评分（综合考虑下载量、安装量、星标、新鲜度）"""
        stats = skill.get("stats", {})
        
        # 下载量得分（权重 30%）
        downloads = stats.get("downloads", 0)
        downloads_score = min(downloads / 1000, 10) * 0.3
        
        # 安装量得分（权重 30%）
        installs = stats.get("installsAllTime", 0)
        installs_score = min(installs / 100, 10) * 0.3
        
        # 星标得分（权重 20%）
        stars = stats.get("stars", 0)
        stars_score = min(stars / 10, 10) * 0.2
        
        # 新鲜度得分（权重 20%）
        updated_at = skill.get("updatedAt", 0)
        if updated_at:
            days_ago = (datetime.now().timestamp() * 1000 - updated_at) / (1000 * 60 * 60 * 24)
            freshness_score = max(10 - days_ago / 30, 0) * 0.2  # 30天内满分，之后递减
        else:
            freshness_score = 0
        
        return downloads_score + installs_score + stars_score + freshness_score
    
    def filter_and_rank_skills(self, skills: List[Dict], limit: int = 25) -> List[Dict]:
        """筛选和排序技能"""
        print(f"📊 正在筛选和排序技能...")
        
        # 加载历史记录，避免重复推荐
        history = self.load_history()
        recently_recommended = set()
        
        # 获取最近7天推荐过的技能
        for record in history[-7*24:]:  # 最近7天的记录（假设每小时一次）
            if "skills" in record:
                recently_recommended.update(s["slug"] for s in record["skills"])
        
        # 过滤掉已安装和最近推荐过的技能
        filtered = []
        for skill in skills:
            slug = skill.get("slug", "")
            if slug and slug not in self.installed_skills and slug not in recently_recommended:
                # 添加评分
                skill["score"] = self.calculate_score(skill)
                skill["recommend_reason"] = self.get_recommend_reason(skill)
                filtered.append(skill)
        
        # 按评分排序
        filtered.sort(key=lambda x: x.get("score", 0), reverse=True)
        
        # 返回前 N 个
        top_skills = filtered[:limit]
        print(f"✅ 筛选出 {len(top_skills)} 个推荐技能")
        
        return top_skills
    
    def get_recommend_reason(self, skill: Dict) -> str:
        """生成推荐原因"""
        reasons = []
        stats = skill.get("stats", {})
        updated_at = skill.get("updatedAt", 0)
        
        # 下载量高
        downloads = stats.get("downloads", 0)
        if downloads > 500:
            reasons.append(f"高下载量（{downloads}）")
        
        # 安装量高
        installs = stats.get("installsAllTime", 0)
        if installs > 50:
            reasons.append(f"高安装量（{installs}）")
        
        # 新发布/更新
        if updated_at:
            days_ago = (datetime.now().timestamp() * 1000 - updated_at) / (1000 * 60 * 60 * 24)
            if days_ago < 7:
                reasons.append("最近更新")
            elif days_ago < 30:
                reasons.append("较新技能")
        
        # 星标多
        stars = stats.get("stars", 0)
        if stars > 5:
            reasons.append(f"高星标（{stars}）")
        
        if not reasons:
            reasons.append("综合评分高")
        
        return " | ".join(reasons)
    
    def load_history(self) -> List[Dict]:
        """加载历史记录"""
        if not self.history_file.exists():
            return []
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def save_history(self, skills: List[Dict]):
        """保存历史记录"""
        history = self.load_history()
        
        record = {
            "timestamp": datetime.now().isoformat(),
            "skills": [{"slug": s["slug"], "score": s.get("score", 0)} for s in skills]
        }
        
        history.append(record)
        
        # 只保留最近30天的记录（假设每小时一次，720条）
        history = history[-720:]
        
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    
    def save_current_skills(self, skills: List[Dict]):
        """保存当前扫描的技能列表"""
        with open(self.current_report_file, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "installed_skills": list(self.installed_skills),
                "recommended_skills": skills
            }, f, ensure_ascii=False, indent=2)
    
    def scan(self, limit: int = 25) -> List[Dict]:
        """执行完整扫描流程"""
        print(f"\n{'='*60}")
        print(f"🚀 OpenClaw Skill Scanner - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        # 1. 获取已安装技能
        print("📦 步骤 1/4: 获取已安装技能...")
        self.installed_skills = self.get_installed_skills()
        print(f"   已安装: {len(self.installed_skills)} 个技能")
        if self.installed_skills:
            print(f"   {', '.join(self.installed_skills)}")
        
        # 2. 从多个来源获取技能
        print("\n🌐 步骤 2/4: 从 ClawHub 获取技能...")
        all_skills = []
        
        # 获取最新技能
        newest = self.fetch_skills_from_clawhub("newest", 200)
        all_skills.extend(newest)
        
        # 获取热门技能（按下载量）
        popular = self.fetch_skills_from_clawhub("downloads", 100)
        all_skills.extend(popular)
        
        # 获取趋势技能
        trending = self.fetch_skills_from_clawhub("trending", 100)
        all_skills.extend(trending)
        
        # 去重
        seen = set()
        unique_skills = []
        for skill in all_skills:
            slug = skill.get("slug", "")
            if slug and slug not in seen:
                seen.add(slug)
                unique_skills.append(skill)
        
        print(f"   去重后: {len(unique_skills)} 个技能")
        
        # 3. 筛选和排序
        print("\n🎯 步骤 3/4: 筛选和排序技能...")
        recommended = self.filter_and_rank_skills(unique_skills, limit)
        
        # 4. 保存结果
        print("\n💾 步骤 4/4: 保存结果...")
        self.save_history(recommended)
        self.save_current_skills(recommended)
        
        print(f"\n{'='*60}")
        print(f"✅ 扫描完成！推荐 {len(recommended)} 个技能")
        print(f"{'='*60}\n")
        
        return recommended

def main():
    scanner = SkillScanner()
    recommended = scanner.scan(limit=25)
    
    # 打印推荐结果
    if recommended:
        print("\n📋 推荐技能列表：\n")
        for i, skill in enumerate(recommended, 1):
            print(f"{i}. {skill.get('displayName', skill.get('slug', 'Unknown'))}")
            print(f"   描述: {skill.get('summary', 'N/A')[:80]}...")
            print(f"   安装: clawhub install {skill.get('slug', '')}")
            print(f"   推荐原因: {skill.get('recommend_reason', 'N/A')}")
            print(f"   评分: {skill.get('score', 0):.2f}")
            print()
    
    return recommended

if __name__ == "__main__":
    main()
