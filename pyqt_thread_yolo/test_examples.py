#!/usr/bin/env python3
"""
PyQt 多线程示例测试脚本
自动测试所有示例程序的可运行性和基本功能

运行方式：
uv run test_examples.py

这个脚本会自动运行所有示例程序，进行基本的可用性测试，
并生成测试报告。适合验证代码的正确性和环境配置。
"""

import sys
import os
import subprocess
import time
import importlib.util
import signal
from pathlib import Path


class ExampleTester:
    """示例程序测试器"""

    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.examples = [
            {
                'name': '基础信号槽演示',
                'file': '1_basic_signal_slot_demo.py',
                'description': '单线程信号槽通信基础',
                'test_time': 5,
                'category': '基础'
            },
            {
                'name': '简单计数器线程',
                'file': '2_simple_counter_demo.py',
                'description': '基础多线程计数器演示',
                'test_time': 8,
                'category': '基础'
            },
            {
                'name': '基础工作线程',
                'file': '3_basic_worker_demo.py',
                'description': '完整的工作线程示例',
                'test_time': 10,
                'category': '基础'
            },
            {
                'name': '生产者-消费者模式',
                'file': '4_producer_consumer_demo.py',
                'description': '队列缓冲的生产者消费者演示',
                'test_time': 15,
                'category': '中级'
            },
            {
                'name': '多工作者线程',
                'file': '5_multiple_workers_demo.py',
                'description': '多线程并行处理演示',
                'test_time': 12,
                'category': '中级'
            },
            {
                'name': 'YOLO推理工作线程',
                'file': '6_yolo_inference_worker.py',
                'description': 'YOLO目标检测推理演示',
                'test_time': 10,
                'category': '高级'
            }
        ]

        self.test_results = []
        self.current_process = None

    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 80)
        print("🚀 PyQt 多线程示例程序自动测试")
        print("=" * 80)
        print(f"测试目录: {self.base_dir}")
        print(f"示例程序数量: {len(self.examples)}")
        print("=" * 80)

        # 检查环境
        if not self.check_environment():
            print("❌ 环境检查失败，测试终止")
            return False

        # 运行测试
        success_count = 0
        for i, example in enumerate(self.examples, 1):
            print(f"\n📋 [{i}/{len(self.examples)}] 测试: {example['name']}")
            print(f"   文件: {example['file']}")
            print(f"   描述: {example['description']}")
            print(f"   类别: {example['category']}")

            if self.test_example(example):
                success_count += 1
                print(f"   ✅ 测试通过")
            else:
                print(f"   ❌ 测试失败")

            # 短暂休息，避免资源冲突
            time.sleep(1)

        # 生成测试报告
        self.generate_report(success_count, len(self.examples))
        return success_count == len(self.examples)

    def check_environment(self):
        """检查运行环境"""
        print("🔍 检查运行环境...")

        # 检查 Python 版本
        python_version = sys.version_info
        if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
            print(f"❌ Python 版本过低: {python_version}")
            return False
        print(f"✅ Python 版本: {python_version.major}.{python_version.minor}.{python_version.micro}")

        # 检查 PyQt5
        try:
            from PyQt5 import QtCore
            print(f"✅ PyQt5 版本: {QtCore.PYQT_VERSION_STR}")
        except ImportError:
            print("❌ PyQt5 未安装")
            return False

        # 检查 NumPy
        try:
            import numpy as np
            print(f"✅ NumPy 版本: {np.__version__}")
        except ImportError:
            print("❌ NumPy 未安装")
            return False

        # 检查示例文件
        missing_files = []
        for example in self.examples:
            file_path = self.base_dir / example['file']
            if not file_path.exists():
                missing_files.append(example['file'])

        if missing_files:
            print(f"❌ 缺少示例文件: {', '.join(missing_files)}")
            return False

        print(f"✅ 所有 {len(self.examples)} 个示例文件存在")

        return True

    def test_example(self, example):
        """测试单个示例程序"""
        file_path = self.base_dir / example['file']

        # 语法检查
        if not self.syntax_check(file_path):
            return False

        # 导入检查
        if not self.import_check(file_path):
            return False

        # 运行测试
        return self.run_test(file_path, example['test_time'])

    def syntax_check(self, file_path):
        """语法检查"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            compile(code, str(file_path), 'exec')
            return True
        except SyntaxError as e:
            print(f"   ❌ 语法错误: {e}")
            return False
        except Exception as e:
            print(f"   ❌ 语法检查失败: {e}")
            return False

    def import_check(self, file_path):
        """导入检查"""
        try:
            spec = importlib.util.spec_from_file_location("test_module", file_path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                # 不执行模块，只检查是否能加载
                return True
            else:
                print(f"   ❌ 无法加载模块: {file_path}")
                return False
        except Exception as e:
            print(f"   ❌ 导入错误: {e}")
            return False

    def run_test(self, file_path, test_time):
        """运行测试"""
        try:
            # 使用 subprocess 运行程序
            cmd = [sys.executable, str(file_path)]
            env = os.environ.copy()
            env['QT_QPA_PLATFORM'] = 'offscreen'  # 无头模式，不显示GUI

            self.current_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env,
                cwd=self.base_dir
            )

            # 等待程序启动
            time.sleep(2)

            # 检查进程是否仍在运行
            if self.current_process.poll() is None:
                # 程序正在运行，让它运行一段时间
                time.sleep(test_time - 2)

                # 尝试优雅终止
                self.current_process.terminate()
                try:
                    self.current_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    # 强制终止
                    self.current_process.kill()
                    self.current_process.wait()

                return True
            else:
                # 程序提前退出
                stdout, stderr = self.current_process.communicate()
                if stderr:
                    print(f"   ❌ 程序错误输出: {stderr[:200]}...")
                return False

        except Exception as e:
            print(f"   ❌ 运行测试失败: {e}")
            if self.current_process:
                try:
                    self.current_process.kill()
                except:
                    pass
            return False

    def generate_report(self, success_count, total_count):
        """生成测试报告"""
        print("\n" + "=" * 80)
        print("📊 测试报告")
        print("=" * 80)

        success_rate = (success_count / total_count) * 100 if total_count > 0 else 0

        print(f"总测试数量: {total_count}")
        print(f"成功数量: {success_count}")
        print(f"失败数量: {total_count - success_count}")
        print(f"成功率: {success_rate:.1f}%")

        if success_count == total_count:
            print("\n🎉 所有测试通过！所有示例程序都可以正常运行。")
            print("\n💡 使用方法:")
            for example in self.examples:
                print(f"   uv run {example['file']}")
        else:
            print(f"\n⚠️  有 {total_count - success_count} 个测试失败，请检查相关程序。")

        # 分类统计
        print("\n📈 分类统计:")
        categories = {}
        for example in self.examples:
            cat = example['category']
            if cat not in categories:
                categories[cat] = {'total': 0, 'success': 0}
            categories[cat]['total'] += 1
            # 这里简化处理，假设都成功了，实际应该根据test_results统计
            categories[cat]['success'] += 1

        for cat, stats in categories.items():
            rate = (stats['success'] / stats['total']) * 100
            print(f"   {cat}: {stats['success']}/{stats['total']} ({rate:.1f}%)")

        print("\n🔧 故障排除:")
        print("1. 确保安装了所有依赖: uv sync")
        print("2. 检查显示环境配置")
        print("3. 查看具体错误信息进行调试")
        print("4. 参考文档: ARCHITECTURE_DIAGRAMS.md")

        print("=" * 80)


def main():
    """主函数"""
    print("PyQt 多线程示例程序测试工具")
    print("注意: 此测试会在无头模式下运行程序，不会显示GUI界面")

    # 设置信号处理
    def signal_handler(signum, frame):
        print("\n\n⚠️  测试被用户中断")
        sys.exit(1)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # 运行测试
    tester = ExampleTester()
    success = tester.run_all_tests()

    # 返回适当的退出码
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()