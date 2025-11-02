#!/usr/bin/env python3
"""
08_log_analyzer.py
多线程日志分析器

这个程序演示了一个实用的多线程应用：
并发分析多个日志文件，提高处理效率。
"""

import threading
import time
import queue
import re
import random
from collections import defaultdict, Counter
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class LogAnalysisResult:
    """日志分析结果"""
    file: str
    line_count: int
    error_count: int
    warning_count: int
    info_count: int
    top_ips: List[str]
    processing_time: float
    errors: List[str]

class LogAnalyzer:
    """多线程日志分析器"""

    def __init__(self, log_files):
        self.log_files = log_files
        self.result_queue = queue.Queue()
        self.results = {}
        self.lock = threading.Lock()
        self.processed_files = 0

    def analyze_single_file(self, filename):
        """分析单个日志文件（模拟）"""
        print(f"[线程 {threading.current_thread().ident}] 开始分析文件: {filename}")
        start_time = time.time()

        # 模拟文件读取和分析
        time.sleep(random.uniform(0.5, 2.0))

        # 模拟分析结果
        line_count = random.randint(100, 10000)
        error_count = random.randint(0, 50)
        warning_count = random.randint(10, 100)
        info_count = line_count - error_count - warning_count

        # 生成模拟的IP地址
        top_ips = [f"192.168.1.{i}" for i in random.sample(range(1, 255), 3)]

        # 生成模拟的错误信息
        errors = [f"Error in line {random.randint(1, line_count)}: {msg}"
                 for msg in ["Connection timeout", "File not found", "Permission denied"][:error_count]]

        processing_time = time.time() - start_time

        analysis_result = LogAnalysisResult(
            file=filename,
            line_count=line_count,
            error_count=error_count,
            warning_count=warning_count,
            info_count=info_count,
            top_ips=top_ips,
            processing_time=processing_time,
            errors=errors
        )

        print(f"[线程 {threading.current_thread().ident}] 分析完成: {filename} "
              f"(耗时 {processing_time:.2f}s)")

        # 将结果放入队列
        self.result_queue.put(analysis_result)

        # 更新处理计数
        with self.lock:
            self.processed_files += 1

    def start_analysis(self):
        """启动多线程分析"""
        print(f"开始多线程日志分析，共 {len(self.log_files)} 个文件...")
        threads = []

        # 创建分析线程
        for i, filename in enumerate(self.log_files):
            thread = threading.Thread(
                target=self.analyze_single_file,
                args=(filename,),
                name=f"LogAnalyzer-{i+1}"
            )
            threads.append(thread)
            thread.start()

        # 等待所有分析完成
        for thread in threads:
            thread.join()

        # 收集结果
        while not self.result_queue.empty():
            result = self.result_queue.get()
            self.results[result.file] = result

        return self.results

    def generate_report(self):
        """生成分析报告"""
        if not self.results:
            print("没有分析结果")
            return

        print("\n" + "="*60)
        print("                 日志分析报告")
        print("="*60)

        # 总体统计
        total_lines = sum(r.line_count for r in self.results.values())
        total_errors = sum(r.error_count for r in self.results.values())
        total_warnings = sum(r.warning_count for r in self.results.values())
        total_info = sum(r.info_count for r in self.results.values())
        total_time = sum(r.processing_time for r in self.results.values())

        print(f"\n📊 总体统计:")
        print(f"  总文件数: {len(self.results)}")
        print(f"  总行数: {total_lines:,}")
        print(f"  总错误数: {total_errors}")
        print(f"  总警告数: {total_warnings}")
        print(f"  总信息数: {total_info}")
        print(f"  总处理时间: {total_time:.2f}秒")

        if total_time > 0:
            print(f"  处理速度: {total_lines/total_time:.0f} 行/秒")

        # 错误率统计
        if total_lines > 0:
            error_rate = (total_errors / total_lines) * 100
            warning_rate = (total_warnings / total_lines) * 100
            print(f"\n📈 质量指标:")
            print(f"  错误率: {error_rate:.2f}%")
            print(f"  警告率: {warning_rate:.2f}%")

        # 文件详情
        print(f"\n📁 各文件详情:")
        print("-" * 60)
        print(f"{'文件名':<20} {'行数':<10} {'错误':<8} {'警告':<8} {'耗时':<10}")
        print("-" * 60)

        # 按行数排序
        sorted_results = sorted(self.results.values(), key=lambda x: x.line_count, reverse=True)

        for result in sorted_results:
            print(f"{result.file:<20} {result.line_count:<10,} "
                  f"{result.error_count:<8} {result.warning_count:<8} "
                  f"{result.processing_time:<10.2f}")

        # IP统计
        all_ips = []
        for result in self.results.values():
            all_ips.extend(result.top_ips)

        if all_ips:
            ip_counter = Counter(all_ips)
            print(f"\n🌐 热门IP地址 (前5名):")
            for ip, count in ip_counter.most_common(5):
                print(f"  {ip}: {count} 次")

        # 错误汇总
        all_errors = []
        for result in self.results.values():
            all_errors.extend(result.errors)

        if all_errors:
            print(f"\n❌ 错误汇总 (共 {len(all_errors)} 个):")
            error_types = Counter([error.split(':')[1].strip() for error in all_errors])
            for error_type, count in error_types.most_common():
                print(f"  {error_type}: {count} 次")

        print("\n" + "="*60)

class ProgressMonitor(threading.Thread):
    """进度监控器"""

    def __init__(self, analyzer, total_files):
        super().__init__(name="ProgressMonitor", daemon=True)
        self.analyzer = analyzer
        self.total_files = total_files
        self.running = True

    def run(self):
        """监控分析进度"""
        while self.running and self.analyzer.processed_files < self.total_files:
            processed = self.analyzer.processed_files
            progress = (processed / self.total_files) * 100
            print(f"\r[进度] 已完成: {processed}/{self.total_files} ({progress:.1f}%)", end="", flush=True)
            time.sleep(0.5)

        if self.analyzer.processed_files >= self.total_files:
            print(f"\r[进度] 已完成: {self.total_files}/{self.total_files} (100.0%) ✓")

    def stop(self):
        """停止监控"""
        self.running = False

def main():
    """主函数"""
    print("=== 多线程日志分析器演示 ===")

    # 模拟日志文件列表
    log_files = [
        "app.log",
        "error.log",
        "access.log",
        "debug.log",
        "system.log",
        "security.log"
    ]

    # 创建分析器
    analyzer = LogAnalyzer(log_files)

    # 创建进度监控器
    monitor = ProgressMonitor(analyzer, len(log_files))
    monitor.start()

    start_time = time.time()

    # 执行分析
    results = analyzer.start_analysis()

    elapsed_time = time.time() - start_time
    monitor.stop()

    print(f"\n分析完成，总耗时: {elapsed_time:.2f} 秒")

    # 生成报告
    analyzer.generate_report()

    # 性能对比
    print(f"\n⚡ 性能分析:")
    print(f"  多线程处理时间: {elapsed_time:.2f}秒")
    estimated_single_time = sum(result.processing_time for result in results.values())
    print(f"  单线程预估时间: {estimated_single_time:.2f}秒")
    if estimated_single_time > 0:
        speedup = estimated_single_time / elapsed_time
        print(f"  加速比: {speedup:.2f}x")

    print("\n=== 关键概念 ===")
    print("1. 并发处理 - 同时分析多个文件")
    print("2. 结果队列 - 线程安全的结果收集")
    print("3. 进度监控 - 实时显示处理进度")
    print("4. 数据结构 - 使用dataclass和Counter简化数据处理")
    print("5. 性能统计 - 量化多线程的性能提升")

if __name__ == "__main__":
    main()