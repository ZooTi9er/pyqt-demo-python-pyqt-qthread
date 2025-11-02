#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_all_experiments.py - 实验程序可执行性测试脚本

本脚本用于测试所有PyQt QThread实验程序的可执行性：
1. 检查所有实验文件的语法正确性
2. 验证导入模块的可用性
3. 测试程序的基本运行能力
4. 生成测试报告
"""

import sys
import os
import time
import traceback
import subprocess
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class TestResult:
    """测试结果"""
    file_name: str
    syntax_check: bool
    import_check: bool
    execution_check: bool
    execution_time: float
    error_message: str = ""
    notes: str = ""

class ExperimentTester:
    """实验程序测试器"""

    def __init__(self, directory: str = "."):
        self.directory = directory
        self.experiment_files = [
            "EXP_01_Basic_Concept.py",
            "EXP_02_Standard_Worker.py",
            "EXP_03_Signal_Connections.py",
            "EXP_04_Lifecycle_Management.py",
            "EXP_05_Common_Mistakes.py",
            "EXP_06_Thread_Safety.py",
            "EXP_07_Debugging_Tools.py",
            "EXP_08_Performance_Optimization.py",
            "EXP_09_File_Processing.py",
            "EXP_10_Network_Download.py",
            "EXP_11_Concurrent_Executor.py",
            "EXP_12_Pattern_Comparison.py",
            "EXP_13_Real_Time_System.py",
            "EXP_14_Memory_Optimization.py",
            "EXP_15_Comprehensive_Project.py"
        ]
        self.test_results: List[TestResult] = []

    def run_all_tests(self) -> Dict[str, any]:
        """运行所有测试"""
        print("=" * 60)
        print("PyQt QThread 实验程序可执行性测试")
        print("=" * 60)
        print(f"测试目录: {os.path.abspath(self.directory)}")
        print(f"测试文件数量: {len(self.experiment_files)}")
        print("-" * 60)

        start_time = time.time()

        # 环境检查
        self._check_environment()

        # 逐个测试文件
        for file_name in self.experiment_files:
            print(f"\n测试文件: {file_name}")
            result = self._test_single_file(file_name)
            self.test_results.append(result)
            self._print_test_result(result)

        # 生成测试报告
        end_time = time.time()
        total_time = end_time - start_time

        report = self._generate_test_report(total_time)
        self._save_test_report(report)

        return report

    def _check_environment(self):
        """检查测试环境"""
        print("\n环境检查:")

        # Python版本
        python_version = sys.version
        print(f"  Python版本: {python_version}")

        # 检查必要的模块
        required_modules = ['PyQt5', 'numpy', 'psutil']
        for module in required_modules:
            try:
                __import__(module)
                print(f"  ✓ {module} 模块可用")
            except ImportError:
                print(f"  ✗ {module} 模块不可用")
                print(f"    请安装: pip install {module}")

        print()

    def _test_single_file(self, file_name: str) -> TestResult:
        """测试单个文件"""
        file_path = os.path.join(self.directory, file_name)
        result = TestResult(file_name, False, False, False, 0.0)

        # 检查文件是否存在
        if not os.path.exists(file_path):
            result.error_message = f"文件不存在: {file_path}"
            return result

        # 1. 语法检查
        syntax_ok, syntax_error = self._check_syntax(file_path)
        result.syntax_check = syntax_ok
        if not syntax_ok:
            result.error_message = f"语法错误: {syntax_error}"
            return result

        # 2. 导入检查
        import_ok, import_error = self._check_import(file_path)
        result.import_check = import_ok
        if not import_ok:
            result.error_message = f"导入错误: {import_error}"
            return result

        # 3. 执行检查（无头模式）
        execution_ok, execution_time, execution_error = self._check_execution(file_path)
        result.execution_check = execution_ok
        result.execution_time = execution_time
        if not execution_ok:
            result.error_message = f"执行错误: {execution_error}"

        return result

    def _check_syntax(self, file_path: str) -> Tuple[bool, str]:
        """检查文件语法"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()

            # 编译检查语法
            compile(code, file_path, 'exec')
            return True, ""

        except SyntaxError as e:
            return False, f"语法错误: {e}"
        except Exception as e:
            return False, f"编译错误: {e}"

    def _check_import(self, file_path: str) -> Tuple[bool, str]:
        """检查文件导入"""
        try:
            # 设置环境变量以避免GUI显示
            old_env = os.environ.get('QT_QPA_PLATFORM')
            os.environ['QT_QPA_PLATFORM'] = 'offscreen'

            # 尝试导入模块
            import importlib.util
            spec = importlib.util.spec_from_file_location("test_module", file_path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                # 只加载模块，不执行main函数
                spec.loader.exec_module(module)

            # 恢复环境变量
            if old_env is not None:
                os.environ['QT_QPA_PLATFORM'] = old_env
            elif 'QT_QPA_PLATFORM' in os.environ:
                del os.environ['QT_QPA_PLATFORM']

            return True, ""

        except ImportError as e:
            return False, f"导入错误: {e}"
        except Exception as e:
            return False, f"模块加载错误: {e}"

    def _check_execution(self, file_path: str) -> Tuple[bool, float, str]:
        """检查文件执行（使用无头模式）"""
        try:
            start_time = time.time()

            # 设置无头模式环境变量
            env = os.environ.copy()
            env['QT_QPA_PLATFORM'] = 'offscreen'
            env['DISPLAY'] = ':99'  # 使用虚拟显示

            # 使用子进程执行文件
            result = subprocess.run(
                [sys.executable, file_path],
                cwd=self.directory,
                env=env,
                capture_output=True,
                text=True,
                timeout=10  # 10秒超时
            )

            execution_time = time.time() - start_time

            # 检查返回码
            if result.returncode == 0:
                return True, execution_time, ""
            else:
                error_msg = result.stderr.strip() if result.stderr else f"退出码: {result.returncode}"
                return False, execution_time, error_msg

        except subprocess.TimeoutExpired:
            return False, 10.0, "执行超时（10秒）"
        except Exception as e:
            return False, 0.0, f"执行错误: {e}"

    def _print_test_result(self, result: TestResult):
        """打印测试结果"""
        status_symbols = {
            (True, True, True): "✓✓✓",
            (True, True, False): "✓✗✗",
            (True, False, False): "✗✗✗",
            (False, False, False): "✗✗✗"
        }

        key = (result.syntax_check, result.import_check, result.execution_check)
        status = status_symbols.get(key, "???")

        print(f"  状态: {status}")
        print(f"    语法检查: {'✓' if result.syntax_check else '✗'}")
        print(f"    导入检查: {'✓' if result.import_check else '✗'}")
        print(f"    执行检查: {'✓' if result.execution_check else '✗'}")

        if result.execution_time > 0:
            print(f"    执行时间: {result.execution_time:.2f}秒")

        if result.error_message:
            print(f"    错误信息: {result.error_message}")

    def _generate_test_report(self, total_time: float) -> Dict[str, any]:
        """生成测试报告"""
        total_files = len(self.test_results)
        syntax_passed = sum(1 for r in self.test_results if r.syntax_check)
        import_passed = sum(1 for r in self.test_results if r.import_check)
        execution_passed = sum(1 for r in self.test_results if r.execution_check)

        report = {
            'summary': {
                'total_files': total_files,
                'syntax_passed': syntax_passed,
                'import_passed': import_passed,
                'execution_passed': execution_passed,
                'total_test_time': total_time,
                'success_rate': (execution_passed / total_files * 100) if total_files > 0 else 0
            },
            'detailed_results': [
                {
                    'file_name': result.file_name,
                    'syntax_check': result.syntax_check,
                    'import_check': result.import_check,
                    'execution_check': result.execution_check,
                    'execution_time': result.execution_time,
                    'error_message': result.error_message,
                    'notes': result.notes
                } for result in self.test_results
            ],
            'recommendations': self._generate_recommendations()
        }

        return report

    def _generate_recommendations(self) -> List[str]:
        """生成建议"""
        recommendations = []

        # 分析失败原因
        syntax_failures = [r for r in self.test_results if not r.syntax_check]
        import_failures = [r for r in self.test_results if not r.import_check]
        execution_failures = [r for r in self.test_results if not r.execution_check]

        if syntax_failures:
            recommendations.append("发现语法错误，请检查代码语法和Python版本兼容性")

        if import_failures:
            recommendations.append("发现导入错误，请确保所有依赖模块已正确安装")

        if execution_failures:
            recommendations.append("发现执行错误，可能是环境配置或代码逻辑问题")

        if not any([syntax_failures, import_failures, execution_failures]):
            recommendations.append("所有测试通过！实验程序可以正常运行")

        return recommendations

    def _save_test_report(self, report: Dict[str, any]):
        """保存测试报告"""
        # 打印摘要报告
        print("\n" + "=" * 60)
        print("测试报告摘要")
        print("=" * 60)

        summary = report['summary']
        print(f"总文件数: {summary['total_files']}")
        print(f"语法检查通过: {summary['syntax_passed']}/{summary['total_files']}")
        print(f"导入检查通过: {summary['import_passed']}/{summary['total_files']}")
        print(f"执行检查通过: {summary['execution_passed']}/{summary['total_files']}")
        print(f"成功率: {summary['success_rate']:.1f}%")
        print(f"总测试时间: {summary['total_test_time']:.2f}秒")

        # 打印失败的文件
        failed_files = [r for r in self.test_results if not r.execution_check]
        if failed_files:
            print(f"\n失败的文件 ({len(failed_files)}个):")
            for result in failed_files:
                print(f"  - {result.file_name}: {result.error_message}")

        # 打印建议
        print(f"\n建议:")
        for i, recommendation in enumerate(report['recommendations'], 1):
            print(f"  {i}. {recommendation}")

        # 保存详细报告到文件
        try:
            import json
            report_file = os.path.join(self.directory, "test_report.json")
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"\n详细测试报告已保存到: {report_file}")
        except Exception as e:
            print(f"\n保存测试报告失败: {e}")

def main():
    """主函数"""
    print("PyQt QThread 实验程序测试工具")
    print("作者: Claude Code Assistant")
    print("=" * 60)

    # 获取当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 创建测试器并运行测试
    tester = ExperimentTester(current_dir)
    report = tester.run_all_tests()

    # 根据测试结果设置退出码
    success_rate = report['summary']['success_rate']
    if success_rate == 100:
        print(f"\n🎉 所有测试通过！实验程序准备就绪。")
        sys.exit(0)
    elif success_rate >= 80:
        print(f"\n⚠️  大部分测试通过 ({success_rate:.1f}%)，但仍有问题需要解决。")
        sys.exit(1)
    else:
        print(f"\n❌ 测试失败较多 ({success_rate:.1f}%)，请检查环境配置和代码。")
        sys.exit(2)

if __name__ == "__main__":
    main()