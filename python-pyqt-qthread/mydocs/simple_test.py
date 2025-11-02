#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的 PyQt QThread 示例测试脚本
"""

import sys
import os
import traceback
from pathlib import Path

def main():
    print("🧪 PyQt QThread 学习资源包 - 简单测试")
    print("=" * 50)

    # 检查文件存在性
    mydocs_path = Path(__file__).parent
    print(f"📁 测试目录: {mydocs_path.absolute()}")

    required_files = [
        "README.md",
        "prd.md",
        "task.md",
        "todolist.md",
        "pyqt_qthread_tutorial.md",
        "examples_guide.md",
        "test_document.md",
        "project_summary.md",
        "basic_qthread_example.py",
        "qthreadpool_example.py",
        "mutex_example.py"
    ]

    print("\n📄 文件检查:")
    existing_files = []
    for file_name in required_files:
        file_path = mydocs_path / file_name
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"  ✅ {file_name} ({size:,} bytes)")
            existing_files.append(file_name)
        else:
            print(f"  ❌ {file_name} - 不存在")

    print(f"\n📊 文件统计: {len(existing_files)}/{len(required_files)} 文件存在")

    # 代码语法检查
    print("\n🔍 代码语法检查:")
    python_files = [f for f in existing_files if f.endswith('.py')]

    for py_file in python_files:
        try:
            file_path = mydocs_path / py_file
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()

            # 语法检查
            compile(code, py_file, 'exec')

            # 统计代码行数
            lines = len(code.splitlines())
            print(f"  ✅ {py_file} - 语法正确 ({lines} 行)")

        except SyntaxError as e:
            print(f"  ❌ {py_file} - 语法错误: {e}")
        except Exception as e:
            print(f"  ❌ {py_file} - 检查失败: {e}")

    # 导入测试
    print("\n🔧 导入测试:")
    sys.path.insert(0, os.getcwd())

    test_modules = [
        ("basic_qthread_example", "基础示例"),
        ("qthreadpool_example", "线程池示例"),
        ("mutex_example", "资源同步示例")
    ]

    for module_name, display_name in test_modules:
        try:
            # 检查文件是否存在
            if f"{module_name}.py" in existing_files:
                module = __import__(module_name)
                print(f"  ✅ {display_name} - 导入成功")

                # 检查关键类
                if module_name == "basic_qthread_example":
                    classes = ["Worker", "ResponsiveWindow"]
                elif module_name == "qthreadpool_example":
                    classes = ["DownloadTask", "ThreadPoolWindow"]
                elif module_name == "mutex_example":
                    classes = ["BankAccount", "MutexExampleWindow"]

                for cls_name in classes:
                    if hasattr(module, cls_name):
                        print(f"    ✅ {cls_name} 类存在")
                    else:
                        print(f"    ❌ {cls_name} 类缺失")
            else:
                print(f"  ⚠️  {display_name} - 文件不存在")

        except ImportError as e:
            print(f"  ❌ {display_name} - 导入失败: {e}")
        except Exception as e:
            print(f"  ❌ {display_name} - 错误: {e}")

    # PyQt 依赖检查
    print("\n📦 PyQt 依赖检查:")
    try:
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtCore import QThread, QObject, pyqtSignal
        from PyQt5.QtGui import QFont
        print("  ✅ PyQt5 核心组件导入成功")

        # 测试 QApplication 创建（不显示窗口）
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        print("  ✅ QApplication 创建成功")

    except ImportError as e:
        print(f"  ❌ PyQt5 导入失败: {e}")
        print("  💡 请运行: pip install PyQt5")
    except Exception as e:
        print(f"  ❌ PyQt5 测试失败: {e}")

    # 文档质量检查
    print("\n📚 文档质量检查:")
    doc_files = [f for f in existing_files if f.endswith('.md')]

    for doc_file in doc_files:
        try:
            file_path = mydocs_path / doc_file
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            lines = len(content.splitlines())
            chars = len(content)

            # 检查内容质量
            has_headers = '#' in content
            has_code_blocks = '```' in content

            quality_indicators = []
            if lines > 100:
                quality_indicators.append("内容丰富")
            if has_headers:
                quality_indicators.append("结构清晰")
            if has_code_blocks:
                quality_indicators.append("包含代码")

            quality_text = ", ".join(quality_indicators) if quality_indicators else "需要改进"

            print(f"  ✅ {doc_file} - {lines} 行, {chars:,} 字符 ({quality_text})")

        except Exception as e:
            print(f"  ❌ {doc_file} - 检查失败: {e}")

    print("\n" + "=" * 50)
    print("🎯 测试完成!")

    # 总结
    total_files = len(required_files)
    existing_count = len(existing_files)
    python_count = len(python_files)
    doc_count = len(doc_files)

    print(f"📊 总结:")
    print(f"  📄 文件完整性: {existing_count}/{total_files} ({existing_count/total_files*100:.1f}%)")
    print(f"  🐍 代码文件: {python_count} 个")
    print(f"  📚 文档文件: {doc_count} 个")

    if existing_count == total_files:
        print("  🎉 所有文件都存在！")
    else:
        missing = total_files - existing_count
        print(f"  ⚠️  缺少 {missing} 个文件")

if __name__ == "__main__":
    main()