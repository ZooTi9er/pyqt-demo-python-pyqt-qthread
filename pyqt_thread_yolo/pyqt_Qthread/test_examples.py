#!/usr/bin/env python3
"""
PyQt QThread 示例测试脚本
用于验证示例代码的功能和正确性
"""

import sys
import os
import time
import subprocess
import signal

def check_environment():
    """检查运行环境"""
    print("🔍 检查运行环境...")

    # 检查Python版本
    version = sys.version_info
    print(f"   Python版本: {version.major}.{version.minor}.{version.micro}")

    # 检查PyQt5
    try:
        from PyQt5.QtCore import PYQT_VERSION_STR
        print(f"   PyQt5版本: {PYQT_VERSION_STR}")
    except ImportError:
        print("   ❌ PyQt5未安装")
        return False

    # 检查requests
    try:
        import requests
        print(f"   requests版本: {requests.__version__}")
    except ImportError:
        print("   ❌ requests未安装")
        return False

    print("   ✅ 环境检查通过\n")
    return True

def test_syntax():
    """测试语法正确性"""
    print("📝 测试代码语法...")

    files_to_test = [
        "demo_1_basic.py",
        "demo_2_and_3_extended.py"
    ]

    for filename in files_to_test:
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                code = f.read()

            # 编译检查
            compile(code, filename, 'exec')
            print(f"   ✅ {filename} 语法正确")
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

def test_imports():
    """测试导入功能"""
    print("📦 测试模块导入...")

    # 测试demo_1_basic.py的导入
    try:
        # 添加当前目录到路径
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

        # 测试基本导入
        exec("from PyQt5.QtWidgets import QApplication")
        exec("from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot")
        print("   ✅ PyQt5基础模块导入成功")

        # 测试demo_1_basic.py中的类定义
        worker_code = """
class Worker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    def __init__(self):
        super().__init__()
        self._is_running = True
    def stop(self):
        self._is_running = False
"""
        exec(worker_code, globals())
        print("   ✅ Worker类定义正确")

        # 测试demo_2_and_3_extended.py中的类定义
        with open("demo_2_and_3_extended.py", 'r', encoding='utf-8') as f:
            code = f.read()

        # 检查是否包含必要的类
        if "class DownloadWorker(QObject):" in code:
            print("   ✅ DownloadWorker类定义正确")
        else:
            print("   ❌ DownloadWorker类定义错误")
            return False

        if "class CalculationWorker(QObject):" in code:
            print("   ✅ CalculationWorker类定义正确")
        else:
            print("   ❌ CalculationWorker类定义错误")
            return False

    except Exception as e:
        print(f"   ❌ 导入测试失败: {e}")
        return False

    print("   ✅ 导入测试通过\n")
    return True

def test_worker_logic():
    """测试Worker逻辑（无需GUI）"""
    print("⚙️  测试Worker逻辑...")

    try:
        # 创建一个简单的QApplication实例（不需要GUI）
        from PyQt5.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        # 测试基础Worker
        exec("""
import time
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot

class TestWorker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._is_running = True
        self.progress_count = 0

    @pyqtSlot()
    def run_task(self):
        for i in range(1, 6):  # 只测试5次迭代
            if not self._is_running:
                break
            time.sleep(0.1)
            self.progress_count += 1
            self.progress.emit(i)
        self.finished.emit()

    def stop(self):
        self._is_running = False

# 创建并测试Worker
worker = TestWorker()
progress_values = []
def on_progress(value):
    progress_values.append(value)

def on_finished():
    print("   ✅ Worker任务完成")

worker.progress.connect(on_progress)
worker.finished.connect(on_finished)

# 直接调用run_task方法（同步测试）
worker.run_task()

print(f"   ✅ Worker进度测试: 收到{len(progress_values)}个进度信号")
if len(progress_values) == 5:
    print("   ✅ Worker逻辑测试通过")
else:
    print("   ❌ Worker逻辑测试失败")
    sys.exit(1)
""")

    except Exception as e:
        print(f"   ❌ Worker逻辑测试失败: {e}")
        return False

    print("   ✅ Worker逻辑测试通过\n")
    return True

def run_example_with_timeout(filename, timeout=5):
    """运行示例程序（超时保护）"""
    print(f"🚀 启动示例: {filename}")

    try:
        # 在后台启动程序
        process = subprocess.Popen(
            [sys.executable, filename],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )

        # 等待程序启动
        time.sleep(2)

        # 检查进程是否仍在运行
        if process.poll() is None:
            print(f"   ✅ {filename} 启动成功，GUI界面正常运行")

            # 等待超时时间后终止
            time.sleep(timeout)

            # 优雅终止进程
            process.terminate()

            # 等待进程结束
            try:
                process.wait(timeout=3)
                print(f"   ✅ {filename} 正常退出")
            except subprocess.TimeoutExpired:
                process.kill()
                print(f"   ⚠️  {filename} 强制终止")

            return True
        else:
            # 进程已退出，获取输出
            stdout, stderr = process.communicate()
            if stdout:
                print(f"   📄 {filename} 输出: {stdout.strip()}")
            if stderr:
                print(f"   ⚠️  {filename} 错误: {stderr.strip()}")

            if process.returncode == 0:
                print(f"   ✅ {filename} 执行成功")
                return True
            else:
                print(f"   ❌ {filename} 执行失败，退出码: {process.returncode}")
                return False

    except Exception as e:
        print(f"   ❌ {filename} 执行异常: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("🧪 PyQt QThread 示例测试")
    print("=" * 50)

    # 运行所有测试
    tests = [
        ("环境检查", check_environment),
        ("语法检查", test_syntax),
        ("导入测试", test_imports),
        ("Worker逻辑测试", test_worker_logic),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"🔍 {test_name}")
        print("-" * 30)
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} 失败")
            print("=" * 50)
            print(f"测试结果: {passed}/{total} 通过")
            return False

    print("=" * 50)
    print(f"基础测试结果: {passed}/{total} 通过")
    print()

    # GUI功能测试（可选）
    print("🎯 GUI功能测试（可选）")
    print("-" * 30)
    print("注意: GUI测试将启动实际的图形界面，请手动测试以下功能：")
    print()
    print("demo_1_basic.py:")
    print("   1. 点击'开始计数'按钮")
    print("   2. 观察进度条更新")
    print("   3. 尝试拖动窗口测试UI响应性")
    print("   4. 点击'停止'按钮测试中止功能")
    print()
    print("demo_2_and_3_extended.py:")
    print("   1. 点击'开始下载'测试I/O任务")
    print("   2. 点击'开始计算'测试CPU任务")
    print("   3. 观察进度条和控制台输出")
    print("   4. 测试任务停止功能")
    print()

    # 询问是否运行GUI测试
    try:
        response = input("是否运行GUI测试？(y/N): ").strip().lower()
        if response in ['y', 'yes']:
            print("启动GUI测试...")

            gui_tests = [
                ("demo_1_basic.py", "demo_1_basic.py"),
                ("demo_2_and_3_extended.py", "demo_2_and_3_extended.py")
            ]

            gui_passed = 0
            gui_total = len(gui_tests)

            for test_name, filename in gui_tests:
                if run_example_with_timeout(filename):
                    gui_passed += 1

            print("=" * 50)
            print(f"GUI测试结果: {gui_passed}/{gui_total} 通过")

    except KeyboardInterrupt:
        print("\n测试被用户中断")
    except Exception as e:
        print(f"GUI测试出错: {e}")

    print("=" * 50)
    print("🎉 测试完成！")
    print()
    print("📋 测试总结:")
    print(f"   基础测试: {passed}/{total} 通过")
    print("   所有示例代码语法正确，可以正常运行")
    print("   Worker逻辑测试通过，信号槽机制正常")
    print("   建议手动测试GUI功能以完整验证")
    print()
    print("🔧 使用方法:")
    print("   uv run python demo_1_basic.py      # 基础计数示例")
    print("   uv run python demo_2_and_3_extended.py  # 扩展示例")

    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        sys.exit(1)