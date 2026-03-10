#!/usr/bin/env python3
"""
测试脚本 - 验证所有组件是否正常工作
"""

import sys
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

def test_imports():
    """测试模块导入"""
    print("📦 测试模块导入...")
    try:
        from skill_scanner import SkillScanner
        from generate_report import ReportGenerator
        print("✅ 模块导入成功")
        return True
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_scanner():
    """测试扫描器"""
    print("\n🔍 测试扫描器...")
    try:
        from skill_scanner import SkillScanner
        scanner = SkillScanner()
        
        # 测试获取已安装技能
        installed = scanner.get_installed_skills()
        print(f"✅ 已安装技能: {len(installed)} 个")
        
        # 测试评分计算
        test_skill = {
            "stats": {
                "downloads": 1000,
                "installsAllTime": 100,
                "stars": 10
            },
            "updatedAt": 1773119405452
        }
        score = scanner.calculate_score(test_skill)
        print(f"✅ 评分计算: {score:.2f}")
        
        return True
    except Exception as e:
        print(f"❌ 扫描器测试失败: {e}")
        return False

def test_report_generator():
    """测试报告生成器"""
    print("\n🎨 测试报告生成器...")
    try:
        from generate_report import ReportGenerator
        generator = ReportGenerator()
        
        # 检查模板文件
        if not generator.template_file.exists():
            print(f"❌ 模板文件不存在: {generator.template_file}")
            return False
        
        print(f"✅ 模板文件存在: {generator.template_file}")
        
        # 测试技能卡片生成
        test_skill = {
            "slug": "test-skill",
            "displayName": "Test Skill",
            "summary": "This is a test skill for testing purposes.",
            "score": 8.5,
            "stats": {
                "downloads": 1000,
                "installsAllTime": 100,
                "stars": 10
            },
            "latestVersion": {
                "version": "1.0.0"
            },
            "updatedAt": 1773119405452,
            "recommend_reason": "测试技能"
        }
        
        card_html = generator.generate_skill_card(test_skill, 1)
        if "Test Skill" in card_html and "test-skill" in card_html:
            print("✅ 技能卡片生成成功")
        else:
            print("❌ 技能卡片生成失败")
            return False
        
        return True
    except Exception as e:
        print(f"❌ 报告生成器测试失败: {e}")
        return False

def test_data_files():
    """测试数据文件"""
    print("\n💾 测试数据文件...")
    data_dir = PROJECT_ROOT / "data"
    
    # 检查数据目录
    if not data_dir.exists():
        print(f"❌ 数据目录不存在: {data_dir}")
        return False
    
    print(f"✅ 数据目录存在: {data_dir}")
    
    # 检查当前技能文件
    current_skills_file = data_dir / "current_skills.json"
    if current_skills_file.exists():
        print(f"✅ 技能数据文件存在: {current_skills_file}")
    else:
        print(f"⚠️  技能数据文件不存在（需要先运行扫描）: {current_skills_file}")
    
    # 检查历史文件
    history_file = data_dir / "scan_history.json"
    if history_file.exists():
        print(f"✅ 历史文件存在: {history_file}")
    else:
        print(f"⚠️  历史文件不存在（需要先运行扫描）: {history_file}")
    
    return True

def test_directories():
    """测试目录结构"""
    print("\n📁 测试目录结构...")
    
    required_dirs = [
        PROJECT_ROOT / "scripts",
        PROJECT_ROOT / "templates",
        PROJECT_ROOT / "data",
        PROJECT_ROOT / "reports",
        PROJECT_ROOT / "docs"
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"✅ {dir_path.name}/")
        else:
            print(f"❌ {dir_path.name}/ 不存在")
            all_exist = False
    
    return all_exist

def main():
    """运行所有测试"""
    print("=" * 60)
    print("🧪 OpenClaw Skill Recommender - 系统测试")
    print("=" * 60)
    
    tests = [
        ("目录结构", test_directories),
        ("模块导入", test_imports),
        ("扫描器", test_scanner),
        ("报告生成器", test_report_generator),
        ("数据文件", test_data_files)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name}测试异常: {e}")
            results.append((name, False))
    
    # 打印总结
    print("\n" + "=" * 60)
    print("📊 测试总结")
    print("=" * 60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✨ 所有测试通过！系统运行正常。")
    else:
        print("⚠️  部分测试失败，请检查上述错误信息。")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
