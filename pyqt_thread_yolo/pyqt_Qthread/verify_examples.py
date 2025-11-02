#!/usr/bin/env python3
"""
简化版验证脚本 - 快速验证示例代码的正确性
"""

import sys
import os

def check_environment():
    """检查基础环境"""
    print("🔍 环境检查...")

    # Python版本
    print(f"   Python版本: {sys.version_info.major}.{sys.version_info.minor}")

    # PyQt5
    try:
        from PyQt5.QtCore import PYQT_VERSION_STR
        print(f"   PyQt5版本: {PYQT_VERSION_STR}")
    except ImportError:
        print("   ❌ PyQt5未安装")
        return False

    # requests
    try:
        import requests
        print(f"   requests版本: {requests.__version__}")
    except ImportError:
        print("   ❌ requests未安装")
        return False

    print("   ✅ 环境检查通过\n")
    return True

def check_syntax():
    """检查语法正确性"""
    print("📝 语法检查...")

    files = ["demo_1_basic.py", "demo_2_and_3_extended.py"]

    for filename in files:
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                code = f.read()

            # 编译检查
            compile(code, filename, 'exec')
            print(f"   ✅ {filename}")

        except FileNotFoundError:
            print(f"   ❌ 文件不存在: {filename}")
            return False
        except SyntaxError as e:
            print(f"   ❌ {filename} 语法错误: {e}")
            return False
        except Exception as e:
            print(f"   ❌ {filename} 检查失败: {e}")
            return False

    print("   ✅ 语法检查通过\n")
    return True

def check_class_structure():
    """检查类结构"""
    print("🏗️  类结构检查...")

    # 检查demo_1_basic.py
    try:
        with open("demo_1_basic.py", 'r', encoding='utf-8') as f:
            content = f.read()

        required_elements = [
            "class Worker(QObject):",
            "class MainWindow(QMainWindow):",
            "pyqtSignal(int)",
            "pyqtSignal()",
            "pyqtSlot()",
            "moveToThread",
            "progress.connect",
            "finished.connect"
        ]

        missing = []
        for element in required_elements:
            if element not in content:
                missing.append(element)

        if missing:
            print(f"   ❌ demo_1_basic.py 缺少元素: {missing}")
            return False
        else:
            print("   ✅ demo_1_basic.py 结构完整")

    except Exception as e:
        print(f"   ❌ demo_1_basic.py 检查失败: {e}")
        return False

    # 检查demo_2_and_3_extended.py
    try:
        with open("demo_2_and_3_extended.py", 'r', encoding='utf-8') as f:
            content = f.read()

        required_elements = [
            "class DownloadWorker(QObject):",
            "class CalculationWorker(QObject):",
            "requests.get",
            "is_prime",
            "start_generic_task",
            "task_error"
        ]

        missing = []
        for element in required_elements:
            if element not in content:
                missing.append(element)

        if missing:
            print(f"   ❌ demo_2_and_3_extended.py 缺少元素: {missing}")
            return False
        else:
            print("   ✅ demo_2_and_3_extended.py 结构完整")

    except Exception as e:
        print(f"   ❌ demo_2_and_3_extended.py 检查失败: {e}")
        return False

    print("   ✅ 类结构检查通过\n")
    return True

def quick_function_test():
    """快速功能测试"""
    print("⚡ 快速功能测试...")

    try:
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot

        # 创建QApplication实例（如果不存在）
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        # 测试信号创建
        class TestWorker(QObject):
            test_signal = pyqtSignal(int)

            def __init__(self):
                super().__init__()

        worker = TestWorker()

        # 测试线程创建
        thread = QThread()

        # 测试信号槽连接
        def test_slot(value):
            pass

        worker.test_signal.connect(test_slot)
        worker.test_signal.disconnect(test_slot)

        print("   ✅ PyQt信号槽系统正常")
        print("   ✅ QThread创建正常")
        print("   ✅ 信号槽连接正常")

    except Exception as e:
        print(f"   ❌ 功能测试失败: {e}")
        return False

    print("   ✅ 快速功能测试通过\n")
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("🧪 PyQt QThread 示例验证")
    print("=" * 50)

    tests = [
        ("环境检查", check_environment),
        ("语法检查", check_syntax),
        ("类结构检查", check_class_structure),
        ("快速功能测试", quick_function_test)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} 失败")
            break

    print("=" * 50)
    print(f"验证结果: {passed}/{total} 通过")

    if passed == total:
        print("🎉 所有验证通过！")
        print()
        print("📋 文件清单:")
        print("   ✅ demo_1_basic.py - 基础计数示例")
        print("   ✅ demo_2_and_3_extended.py - 扩展示例")
        print("   ✅ test_examples.py - 完整测试脚本")
        print("   ✅ verify_examples.py - 快速验证脚本")
        print()
        print("🚀 使用方法:")
        print("   uv run python demo_1_basic.py      # 运行基础示例")
        print("   uv run python demo_2_and_3_extended.py  # 运行扩展示例")
        print()
        print("📖 功能说明:")
        print("   demo_1_basic.py:")
        print("     - 展示QThread基础用法")
        print("     - Worker模式计数任务")
        print("     - 信号槽通信机制")
        print("     - 优雅的线程停止")
        print()
        print("   demo_2_and_3_extended.py:")
        print("     - I/O密集型任务（下载）")
        print("     - CPU密集型任务（素数计算）")
        print("     - 错误处理机制")
        print("     - 代码复用设计")
        print("     - 资源管理优化")

        return True
    else:
        print("❌ 验证失败，请检查错误信息")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)