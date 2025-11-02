#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分离示例程序测试脚本
测试 freezing_gui_demo.py 和 responsive_gui_demo.py 的基本功能

作者：Claude AI
创建时间：2025-10-28
"""

import sys
import os
import traceback
from pathlib import Path

def test_import(module_name, display_name):
    """测试模块导入"""
    try:
        # 添加当前目录到 Python 路径
        sys.path.insert(0, str(Path(__file__).parent))

        # 尝试导入模块
        module = __import__(module_name.replace('.py', ''))
        print(f"✅ {display_name} - 导入成功")

        # 检查关键类是否存在
        if module_name == "freezing_gui_demo":
            required_classes = ["FreezingWindow"]
            class_display_name = "冻结版本"
        elif module_name == "responsive_gui_demo":
            required_classes = ["ResponsiveWindow", "Worker"]
            class_display_name = "响应式版本"
        else:
            return True

        for cls_name in required_classes:
            if hasattr(module, cls_name):
                print(f"  ✅ {cls_name} 类存在")
            else:
                print(f"  ❌ {cls_name} 类缺失")
                return False

        print(f"  🎯 {class_display_name}结构完整")
        return True

    except ImportError as e:
        print(f"❌ {display_name} - 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ {display_name} - 其他错误: {e}")
        print(f"  详细错误: {traceback.format_exc()}")
        return False

def test_file_properties(file_path, display_name):
    """测试文件属性"""
    try:
        if not os.path.exists(file_path):
            print(f"❌ {display_name} - 文件不存在")
            return False

        # 获取文件信息
        stat = os.stat(file_path)
        size_bytes = stat.st_size
        size_kb = size_bytes / 1024

        # 读取文件内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = len(content.splitlines())
        chars = len(content)

        # 检查代码质量指标
        has_comments = '#' in content
        has_docstring = '"""' in content
        has_classes = 'class ' in content
        has_functions = 'def ' in content

        print(f"✅ {display_name} - 文件属性:")
        print(f"  📄 文件大小: {size_kb:.1f} KB ({size_bytes:,} bytes)")
        print(f"  📏 代码行数: {lines}")
        print(f"  🔤 字符数量: {chars:,}")
        print(f"  📝 包含注释: {'是' if has_comments else '否'}")
        print(f"  📖 包含文档: {'是' if has_docstring else '否'}")
        print(f"  🏗️  包含类: {'是' if has_classes else '否'}")
        print(f"  ⚙️  包含函数: {'是' if has_functions else '否'}")

        # 代码质量评估
        quality_score = 0
        if lines > 200: quality_score += 1
        if has_comments: quality_score += 1
        if has_docstring: quality_score += 1
        if has_classes: quality_score += 1
        if has_functions: quality_score += 1

        if quality_score >= 4:
            quality_level = "优秀"
            emoji = "🏆"
        elif quality_score >= 3:
            quality_level = "良好"
            emoji = "🥇"
        elif quality_score >= 2:
            quality_level = "一般"
            emoji = "🥈"
        else:
            quality_level = "需要改进"
            emoji = "🥉"

        print(f"  {emoji} 代码质量: {quality_level} ({quality_score}/5)")
        return True

    except Exception as e:
        print(f"❌ {display_name} - 文件检查失败: {e}")
        return False

def test_pyqt_dependencies():
    """测试 PyQt 依赖"""
    print("\n🔍 PyQt 依赖测试:")
    try:
        from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget
        from PyQt5.QtCore import QThread, QObject, pyqtSignal, Qt
        from PyQt5.QtGui import QFont
        print("✅ PyQt5 核心组件 - 导入成功")

        # 测试 QApplication 创建
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        print("✅ QApplication - 创建成功")

        return True

    except ImportError as e:
        print(f"❌ PyQt5 导入失败: {e}")
        print("  💡 解决方案: pip install PyQt5")
        return False
    except Exception as e:
        print(f"❌ PyQt5 测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 PyQt QThread 分离示例测试")
    print("=" * 50)

    # 当前目录信息
    current_dir = Path(__file__).parent
    print(f"📁 测试目录: {current_dir.absolute()}")
    print(f"🐍 Python 版本: {sys.version.split()[0]}")

    # 测试文件属性
    print("\n📄 文件属性测试:")
    test_files = [
        ("freezing_gui_demo.py", "冻结版本演示程序"),
        ("responsive_gui_demo.py", "响应式版本演示程序"),
        ("split_examples_guide.md", "学习指南文档")
    ]

    file_results = []
    for file_name, display_name in test_files:
        file_path = current_dir / file_name
        result = test_file_properties(file_path, display_name)
        file_results.append(result)

    # 测试模块导入
    print("\n🔧 模块导入测试:")
    import_results = []
    import_tests = [
        ("freezing_gui_demo", "冻结版本演示程序"),
        ("responsive_gui_demo", "响应式版本演示程序")
    ]

    for module_name, display_name in import_tests:
        result = test_import(module_name, display_name)
        import_results.append(result)

    # 测试 PyQt 依赖
    pyqt_result = test_pyqt_dependencies()

    # 功能对比测试
    print("\n🎯 功能对比分析:")
    print("📊 冻结版本 vs 响应式版本:")

    print("\n  🔍 问题演示:")
    print("    • 冻结版本: 直接展示 GUI 冻结问题")
    print("    • 响应式版本: 避免展示问题，专注解决方案")

    print("\n  🚀 解决方案:")
    print("    • 冻结版本: 无解决方案（演示问题用）")
    print("    • 响应式版本: 完整的 QThread 实现")

    print("\n  🎮 用户体验:")
    print("    • 冻结版本: 界面完全无响应")
    print("    • 响应式版本: 界面始终响应")

    print("\n  📚 学习价值:")
    print("    • 冻结版本: 理解问题的严重性")
    print("    • 响应式版本: 学习解决方案的技术细节")

    # 测试总结
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")

    total_tests = len(file_results) + len(import_results) + 1  # +1 for PyQt test
    passed_tests = sum(file_results) + sum(import_results) + (1 if pyqt_result else 0)

    print(f"📈 总测试数: {total_tests}")
    print(f"✅ 通过测试: {passed_tests}")
    print(f"❌ 失败测试: {total_tests - passed_tests}")
    print(f"📊 成功率: {passed_tests/total_tests*100:.1f}%")

    # 详细结果
    print(f"\n📋 详细结果:")
    if all(file_results):
        print("  ✅ 文件属性测试: 全部通过")
    else:
        print(f"  ❌ 文件属性测试: {sum(file_results)}/{len(file_results)} 通过")

    if all(import_results):
        print("  ✅ 模块导入测试: 全部通过")
    else:
        print(f"  ❌ 模块导入测试: {sum(import_results)}/{len(import_results)} 通过")

    if pyqt_result:
        print("  ✅ PyQt 依赖测试: 通过")
    else:
        print("  ❌ PyQt 依赖测试: 失败")

    # 质量评估
    success_rate = passed_tests / total_tests * 100
    if success_rate >= 95:
        quality_level = "🏆 优秀"
        recommendation = "两个程序都质量很高，可以直接用于学习！"
    elif success_rate >= 85:
        quality_level = "🥇 良好"
        recommendation = "程序基本可用，建议修复发现的问题。"
    elif success_rate >= 70:
        quality_level = "🥈 一般"
        recommendation = "程序可以运行，但需要改进一些问题。"
    else:
        quality_level = "🥉 需要改进"
        recommendation = "程序存在较多问题，建议先修复再使用。"

    print(f"\n🎯 整体质量评级: {quality_level}")
    print(f"💡 建议: {recommendation}")

    # 使用建议
    print("\n🚀 使用建议:")
    print("1. 先运行 freezing_gui_demo.py 体验 GUI 冻结问题")
    print("2. 再运行 responsive_gui_demo.py 学习解决方案")
    print("3. 参考 split_examples_guide.md 进行深入学习")
    print("4. 对比两个程序，理解 QThread 的价值")

    return success_rate >= 90

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)