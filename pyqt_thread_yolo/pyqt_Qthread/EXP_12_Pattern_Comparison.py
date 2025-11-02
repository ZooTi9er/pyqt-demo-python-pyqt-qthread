#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_12_Pattern_Comparison.py - 线程模式对比分析实验

本实验演示不同多线程模式的性能对比和适用场景分析：
1. 继承 QThread 模式 vs moveToThread 模式
2. 线程池 vs 独立线程
3. 同步 vs 异步通信模式
4. 性能基准测试
5. 内存使用对比分析

对应文档：pyqt_qthread_class.md 第七部分：企业级应用架构 (line 1376-1460)
"""

import sys
import time
import threading
import psutil
import gc
from typing import Dict, List, Optional, Any, Callable
from concurrent.futures import ThreadPoolExecutor
from queue import Queue, Empty
from dataclasses import dataclass
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QLineEdit, QSplitter, QComboBox, QChart, QChartView,
                            QLineSeries, QValueAxis, QLegend)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QPainter

@dataclass
class BenchmarkResult:
    """基准测试结果"""
    pattern_name: str
    execution_time: float
    memory_usage: float
    cpu_usage: float
    thread_count: int
    success_count: int
    error_count: int
    throughput: float  # 任务/秒

class InheritThreadWorker(QThread):
    """
    继承 QThread 模式的 Worker
    """
    progress = pyqtSignal(int)
    result_ready = pyqtSignal(str, object)
    error_occurred = pyqtSignal(str, str)

    def __init__(self, worker_id: str, task_count: int = 100):
        super().__init__()
        self.worker_id = worker_id
        self.task_count = task_count
        self._is_running = True

    def run(self):
        """在工作线程中执行任务"""
        try:
            results = []
            for i in range(self.task_count):
                if not self._is_running:
                    break

                # 模拟工作负载
                result = self._simulate_work(i)
                results.append(result)

                # 发送进度信号
                progress = int(((i + 1) / self.task_count) * 100)
                self.progress.emit(progress)

            self.result_ready.emit(self.worker_id, results)

        except Exception as e:
            self.error_occurred.emit(self.worker_id, str(e))

    def _simulate_work(self, task_id: int) -> dict:
        """模拟工作负载"""
        # CPU密集型任务
        import math
        result = sum(math.sqrt(i) for i in range(1000))

        # 模拟一些I/O延迟
        time.sleep(0.001)

        return {
            'task_id': task_id,
            'worker_id': self.worker_id,
            'result': result,
            'timestamp': time.time()
        }

    def stop(self):
        """停止工作线程"""
        self._is_running = False
        self.requestInterruption()

class MoveToThreadWorker(QObject):
    """
    moveToThread 模式的 Worker
    """
    progress = pyqtSignal(int)
    result_ready = pyqtSignal(str, object)
    error_occurred = pyqtSignal(str, str)
    finished = pyqtSignal()

    def __init__(self, worker_id: str, task_count: int = 100):
        super().__init__()
        self.worker_id = worker_id
        self.task_count = task_count
        self._is_running = True

    @pyqtSlot()
    def execute(self):
        """执行工作任务"""
        try:
            results = []
            for i in range(self.task_count):
                if not self._is_running:
                    break

                result = self._simulate_work(i)
                results.append(result)

                progress = int(((i + 1) / self.task_count) * 100)
                self.progress.emit(progress)

            self.result_ready.emit(self.worker_id, results)
            self.finished.emit()

        except Exception as e:
            self.error_occurred.emit(self.worker_id, str(e))

    def _simulate_work(self, task_id: int) -> dict:
        """模拟工作负载"""
        import math
        result = sum(math.sqrt(i) for i in range(1000))
        time.sleep(0.001)

        return {
            'task_id': task_id,
            'worker_id': self.worker_id,
            'result': result,
            'timestamp': time.time()
        }

    def stop(self):
        """停止工作"""
        self._is_running = False

class RunnableTaskWorker(QObject):
    """
    QRunnable 线程池模式的 Worker
    """
    def __init__(self, task_id: int, worker_id: str):
        super().__init__()
        self.task_id = task_id
        self.worker_id = worker_id

    def run(self):
        """执行任务"""
        import math
        result = sum(math.sqrt(i) for i in range(1000))
        time.sleep(0.001)

        return {
            'task_id': self.task_id,
            'worker_id': self.worker_id,
            'result': result,
            'timestamp': time.time()
        }

class SynchronousWorker(QObject):
    """
    同步通信模式的 Worker
    """
    progress = pyqtSignal(int)
    result_ready = pyqtSignal(str, object)

    def __init__(self, worker_id: str, task_count: int = 100):
        super().__init__()
        self.worker_id = worker_id
        self.task_count = task_count

    @pyqtSlot()
    def execute(self):
        """同步执行任务"""
        results = []
        for i in range(self.task_count):
            result = self._do_work(i)
            results.append(result)

            # 立即发送进度信号（同步）
            self.progress.emit(int(((i + 1) / self.task_count) * 100))

        self.result_ready.emit(self.worker_id, results)

    def _do_work(self, task_id: int) -> dict:
        """执行单个任务"""
        import math
        result = sum(math.sqrt(i) for i in range(1000))
        time.sleep(0.001)

        return {
            'task_id': task_id,
            'worker_id': self.worker_id,
            'result': result,
            'timestamp': time.time()
        }

class AsynchronousWorker(QObject):
    """
    异步通信模式的 Worker
    """
    progress = pyqtSignal(int)
    result_ready = pyqtSignal(str, object)
    batch_completed = pyqtSignal(str, list)

    def __init__(self, worker_id: str, task_count: int = 100, batch_size: int = 10):
        super().__init__()
        self.worker_id = worker_id
        self.task_count = task_count
        self.batch_size = batch_size

    @pyqtSlot()
    def execute(self):
        """异步执行任务（批量处理）"""
        batch_results = []

        for i in range(0, self.task_count, self.batch_size):
            batch = []
            for j in range(i, min(i + self.batch_size, self.task_count)):
                result = self._do_work(j)
                batch.append(result)

            # 批量发送结果
            batch_results.extend(batch)
            self.batch_completed.emit(self.worker_id, batch)

            # 发送总体进度
            progress = int(((i + self.batch_size) / self.task_count) * 100)
            self.progress.emit(min(progress, 100))

        self.result_ready.emit(self.worker_id, batch_results)

    def _do_work(self, task_id: int) -> dict:
        """执行单个任务"""
        import math
        result = sum(math.sqrt(i) for i in range(1000))
        time.sleep(0.001)

        return {
            'task_id': task_id,
            'worker_id': self.worker_id,
            'result': result,
            'timestamp': time.time()
        }

class PatternBenchmark(QObject):
    """
    线程模式基准测试器
    """
    benchmark_started = pyqtSignal(str)
    benchmark_progress = pyqtSignal(int)
    benchmark_completed = pyqtSignal(str, BenchmarkResult)
    all_benchmarks_finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.current_results: Dict[str, BenchmarkResult] = {}
        self.benchmark_queue = Queue()
        self._is_running = False

    def run_benchmark(self, pattern_name: str, pattern_func: Callable, **kwargs) -> None:
        """运行单个基准测试"""
        self.benchmark_queue.put((pattern_name, pattern_func, kwargs))

        if not self._is_running:
            self._is_running = True
            self._process_benchmarks()

    def run_all_benchmarks(self) -> None:
        """运行所有基准测试"""
        benchmarks = [
            ("继承QThread模式", self._benchmark_inherit_thread),
            ("moveToThread模式", self._benchmark_move_to_thread),
            ("线程池模式", self._benchmark_thread_pool),
            ("同步通信模式", self._benchmark_synchronous),
            ("异步通信模式", self._benchmark_asynchronous),
        ]

        for pattern_name, pattern_func in benchmarks:
            self.run_benchmark(pattern_name, pattern_func)

    def _process_benchmarks(self):
        """处理基准测试队列"""
        while not self.benchmark_queue.empty() and self._is_running:
            try:
                pattern_name, pattern_func, kwargs = self.benchmark_queue.get_nowait()
                self.benchmark_started.emit(pattern_name)

                # 执行基准测试
                result = pattern_func(**kwargs)
                self.current_results[pattern_name] = result

                self.benchmark_completed.emit(pattern_name, result)

            except Empty:
                break
            except Exception as e:
                print(f"基准测试错误: {e}")

        if self.benchmark_queue.empty():
            self._is_running = False
            self.all_benchmarks_finished.emit()

    def _benchmark_inherit_thread(self, thread_count: int = 4, tasks_per_thread: int = 50) -> BenchmarkResult:
        """基准测试：继承 QThread 模式"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()

        threads = []
        results = []
        success_count = 0
        error_count = 0

        # 创建线程
        for i in range(thread_count):
            worker = InheritThreadWorker(f"inherit_{i}", tasks_per_thread)
            worker.result_ready.connect(lambda wid, res: results.extend(res))
            worker.error_occurred.connect(lambda wid, err: globals().update(error_count=error_count+1))
            threads.append(worker)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待完成
        for thread in threads:
            thread.wait()

        end_time = time.time()
        end_memory = self._get_memory_usage()
        end_cpu = self._get_cpu_usage()

        success_count = len(results)
        execution_time = end_time - start_time
        throughput = success_count / execution_time if execution_time > 0 else 0

        return BenchmarkResult(
            pattern_name="继承QThread模式",
            execution_time=execution_time,
            memory_usage=end_memory - start_memory,
            cpu_usage=end_cpu - start_cpu,
            thread_count=thread_count,
            success_count=success_count,
            error_count=error_count,
            throughput=throughput
        )

    def _benchmark_move_to_thread(self, thread_count: int = 4, tasks_per_thread: int = 50) -> BenchmarkResult:
        """基准测试：moveToThread 模式"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()

        threads = []
        workers = []
        results = []
        success_count = 0
        error_count = 0

        # 创建线程和Worker
        for i in range(thread_count):
            thread = QThread()
            worker = MoveToThreadWorker(f"movetothread_{i}", tasks_per_thread)
            worker.moveToThread(thread)

            worker.result_ready.connect(lambda wid, res: results.extend(res))
            worker.error_occurred.connect(lambda wid, err: globals().update(error_count=error_count+1))

            thread.started.connect(worker.execute)
            threads.append(thread)
            workers.append(worker)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待完成
        for thread in threads:
            thread.wait()

        end_time = time.time()
        end_memory = self._get_memory_usage()
        end_cpu = self._get_cpu_usage()

        success_count = len(results)
        execution_time = end_time - start_time
        throughput = success_count / execution_time if execution_time > 0 else 0

        return BenchmarkResult(
            pattern_name="moveToThread模式",
            execution_time=execution_time,
            memory_usage=end_memory - start_memory,
            cpu_usage=end_cpu - start_cpu,
            thread_count=thread_count,
            success_count=success_count,
            error_count=error_count,
            throughput=throughput
        )

    def _benchmark_thread_pool(self, thread_count: int = 4, total_tasks: int = 200) -> BenchmarkResult:
        """基准测试：线程池模式"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()

        results = []
        success_count = 0
        error_count = 0

        with ThreadPoolExecutor(max_workers=thread_count) as executor:
            futures = []
            for i in range(total_tasks):
                future = executor.submit(self._run_runnable_task, i, f"pool")
                futures.append(future)

            for future in futures:
                try:
                    result = future.result()
                    results.append(result)
                    success_count += 1
                except Exception:
                    error_count += 1

        end_time = time.time()
        end_memory = self._get_memory_usage()
        end_cpu = self._get_cpu_usage()

        execution_time = end_time - start_time
        throughput = success_count / execution_time if execution_time > 0 else 0

        return BenchmarkResult(
            pattern_name="线程池模式",
            execution_time=execution_time,
            memory_usage=end_memory - start_memory,
            cpu_usage=end_cpu - start_cpu,
            thread_count=thread_count,
            success_count=success_count,
            error_count=error_count,
            throughput=throughput
        )

    def _run_runnable_task(self, task_id: int, worker_id: str) -> dict:
        """运行可执行任务"""
        import math
        result = sum(math.sqrt(i) for i in range(1000))
        time.sleep(0.001)

        return {
            'task_id': task_id,
            'worker_id': worker_id,
            'result': result,
            'timestamp': time.time()
        }

    def _benchmark_synchronous(self, thread_count: int = 4, tasks_per_thread: int = 50) -> BenchmarkResult:
        """基准测试：同步通信模式"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()

        threads = []
        workers = []
        results = []
        success_count = 0
        error_count = 0

        # 创建线程和Worker
        for i in range(thread_count):
            thread = QThread()
            worker = SynchronousWorker(f"sync_{i}", tasks_per_thread)
            worker.moveToThread(thread)

            worker.result_ready.connect(lambda wid, res: results.extend(res))

            thread.started.connect(worker.execute)
            threads.append(thread)
            workers.append(worker)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待完成
        for thread in threads:
            thread.wait()

        end_time = time.time()
        end_memory = self._get_memory_usage()
        end_cpu = self._get_cpu_usage()

        success_count = len(results)
        execution_time = end_time - start_time
        throughput = success_count / execution_time if execution_time > 0 else 0

        return BenchmarkResult(
            pattern_name="同步通信模式",
            execution_time=execution_time,
            memory_usage=end_memory - start_memory,
            cpu_usage=end_cpu - start_cpu,
            thread_count=thread_count,
            success_count=success_count,
            error_count=error_count,
            throughput=throughput
        )

    def _benchmark_asynchronous(self, thread_count: int = 4, tasks_per_thread: int = 50) -> BenchmarkResult:
        """基准测试：异步通信模式"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()

        threads = []
        workers = []
        results = []
        success_count = 0
        error_count = 0

        # 创建线程和Worker
        for i in range(thread_count):
            thread = QThread()
            worker = AsynchronousWorker(f"async_{i}", tasks_per_thread, batch_size=10)
            worker.moveToThread(thread)

            worker.result_ready.connect(lambda wid, res: results.extend(res))
            worker.batch_completed.connect(lambda wid, batch: results.extend(batch))

            thread.started.connect(worker.execute)
            threads.append(thread)
            workers.append(worker)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待完成
        for thread in threads:
            thread.wait()

        end_time = time.time()
        end_memory = self._get_memory_usage()
        end_cpu = self._get_cpu_usage()

        success_count = len(results)
        execution_time = end_time - start_time
        throughput = success_count / execution_time if execution_time > 0 else 0

        return BenchmarkResult(
            pattern_name="异步通信模式",
            execution_time=execution_time,
            memory_usage=end_memory - start_memory,
            cpu_usage=end_cpu - start_cpu,
            thread_count=thread_count,
            success_count=success_count,
            error_count=error_count,
            throughput=throughput
        )

    def _get_memory_usage(self) -> float:
        """获取内存使用量（MB）"""
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024

    def _get_cpu_usage(self) -> float:
        """获取CPU使用率（%）"""
        return psutil.cpu_percent()

    def get_results(self) -> Dict[str, BenchmarkResult]:
        """获取所有测试结果"""
        return self.current_results

class PatternComparisonWindow(QMainWindow):
    """
    线程模式对比分析演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_12: 线程模式对比分析实验")
        self.setGeometry(100, 100, 1400, 900)

        # 基准测试器
        self.benchmark = PatternBenchmark()

        # 初始化UI
        self._setup_ui()

        # 连接信号
        self.benchmark.benchmark_started.connect(self._on_benchmark_started)
        self.benchmark.benchmark_progress.connect(self._on_benchmark_progress)
        self.benchmark.benchmark_completed.connect(self._on_benchmark_completed)
        self.benchmark.all_benchmarks_finished.connect(self._on_all_benchmarks_finished)

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("线程模式对比分析实验")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：基准测试
        self._create_benchmark_tab(tab_widget)

        # 选项卡2：性能对比
        self._create_performance_tab(tab_widget)

        # 选项卡3：详细分析
        self._create_analysis_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        self.progress_bar = QProgressBar()
        status_layout.addWidget(QLabel("状态:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(QLabel("进度:"))
        status_layout.addWidget(self.progress_bar)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_benchmark_tab(self, parent):
        """创建基准测试选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 测试配置
        config_group = QGroupBox("测试配置")
        config_layout = QVBoxLayout()

        # 线程数配置
        thread_layout = QHBoxLayout()
        thread_layout.addWidget(QLabel("线程数:"))
        self.thread_count_spin = QSpinBox()
        self.thread_count_spin.setRange(1, 16)
        self.thread_count_spin.setValue(4)
        thread_layout.addWidget(self.thread_count_spin)

        thread_layout.addWidget(QLabel("每线程任务数:"))
        self.tasks_per_thread_spin = QSpinBox()
        self.tasks_per_thread_spin.setRange(10, 200)
        self.tasks_per_thread_spin.setValue(50)
        thread_layout.addWidget(self.tasks_per_thread_spin)

        thread_layout.addStretch()
        config_layout.addLayout(thread_layout)

        # 测试控制
        control_layout = QHBoxLayout()
        self.run_all_button = QPushButton("运行所有测试")
        self.run_single_button = QPushButton("运行单个测试")
        self.stop_button = QPushButton("停止测试")
        self.clear_button = QPushButton("清除结果")

        control_layout.addWidget(self.run_all_button)
        control_layout.addWidget(self.run_single_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.clear_button)
        control_layout.addStretch()

        config_layout.addLayout(control_layout)
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 测试选择
        selection_group = QGroupBox("测试选择")
        selection_layout = QVBoxLayout()

        self.inherit_checkbox = QCheckBox("继承 QThread 模式")
        self.inherit_checkbox.setChecked(True)
        self.movetothread_checkbox = QCheckBox("moveToThread 模式")
        self.movetothread_checkbox.setChecked(True)
        self.threadpool_checkbox = QCheckBox("线程池模式")
        self.threadpool_checkbox.setChecked(True)
        self.sync_checkbox = QCheckBox("同步通信模式")
        self.sync_checkbox.setChecked(True)
        self.async_checkbox = QCheckBox("异步通信模式")
        self.async_checkbox.setChecked(True)

        selection_layout.addWidget(self.inherit_checkbox)
        selection_layout.addWidget(self.movetothread_checkbox)
        selection_layout.addWidget(self.threadpool_checkbox)
        selection_layout.addWidget(self.sync_checkbox)
        selection_layout.addWidget(self.async_checkbox)

        selection_group.setLayout(selection_layout)
        layout.addWidget(selection_group)

        # 测试日志
        log_group = QGroupBox("测试日志")
        log_layout = QVBoxLayout()
        self.benchmark_log = QTextEdit()
        self.benchmark_log.setFont(QFont("Courier", 9))
        self.benchmark_log.setMaximumHeight(200)
        log_layout.addWidget(self.benchmark_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "基准测试")

        # 连接信号
        self.run_all_button.clicked.connect(self._run_all_benchmarks)
        self.run_single_button.clicked.connect(self._run_single_benchmark)
        self.stop_button.clicked.connect(self._stop_benchmarks)
        self.clear_button.clicked.connect(self._clear_results)

    def _create_performance_tab(self, parent):
        """创建性能对比选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 性能对比表格
        table_group = QGroupBox("性能对比结果")
        table_layout = QVBoxLayout()
        self.performance_table = QTableWidget()
        self.performance_table.setColumnCount(8)
        self.performance_table.setHorizontalHeaderLabels([
            "模式", "执行时间(s)", "内存使用(MB)", "CPU使用(%)",
            "线程数", "成功任务", "失败任务", "吞吐量(任务/s)"
        ])
        self.performance_table.horizontalHeader().setStretchLastSection(True)
        table_layout.addWidget(self.performance_table)
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)

        widget.setLayout(layout)
        parent.addTab(widget, "性能对比")

    def _create_analysis_tab(self, parent):
        """创建详细分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 分析报告
        report_group = QGroupBox("分析报告")
        report_layout = QVBoxLayout()
        self.analysis_text = QTextEdit()
        self.analysis_text.setFont(QFont("Courier", 10))
        report_layout.addWidget(self.analysis_text)
        report_group.setLayout(report_layout)
        layout.addWidget(report_group)

        # 推荐建议
        recommendation_group = QGroupBox("推荐建议")
        recommendation_layout = QVBoxLayout()
        self.recommendation_text = QTextEdit()
        self.recommendation_text.setFont(QFont("Arial", 10))
        recommendation_layout.addWidget(self.recommendation_text)
        recommendation_group.setLayout(recommendation_layout)
        layout.addWidget(recommendation_group)

        widget.setLayout(layout)
        parent.addTab(widget, "详细分析")

    def _run_all_benchmarks(self):
        """运行所有基准测试"""
        self._clear_results()
        self.status_label.setText("正在运行所有基准测试...")
        self.benchmark.run_all_benchmarks()

    def _run_single_benchmark(self):
        """运行单个基准测试"""
        # 这里可以根据选择的复选框运行相应的测试
        # 简化实现，运行所有测试
        self._run_all_benchmarks()

    def _stop_benchmarks(self):
        """停止基准测试"""
        self.benchmark._is_running = False
        self.status_label.setText("基准测试已停止")

    def _clear_results(self):
        """清除结果"""
        self.benchmark.current_results.clear()
        self.performance_table.setRowCount(0)
        self.analysis_text.clear()
        self.recommendation_text.clear()
        self.benchmark_log.clear()
        self.status_label.setText("结果已清除")

    def _on_benchmark_started(self, pattern_name: str):
        """基准测试开始"""
        self._add_log(f"开始测试: {pattern_name}")
        self.status_label.setText(f"正在测试: {pattern_name}")

    def _on_benchmark_progress(self, progress: int):
        """基准测试进度"""
        self.progress_bar.setValue(progress)

    def _on_benchmark_completed(self, pattern_name: str, result: BenchmarkResult):
        """基准测试完成"""
        self._add_log(f"完成测试: {pattern_name} - 吞吐量: {result.throughput:.1f} 任务/s")
        self._update_performance_table(result)
        self._update_analysis()

    def _on_all_benchmarks_finished(self):
        """所有基准测试完成"""
        self.status_label.setText("所有基准测试完成")
        self.progress_bar.setValue(100)
        self._generate_recommendations()

    def _update_performance_table(self, result: BenchmarkResult):
        """更新性能对比表格"""
        row = self.performance_table.rowCount()
        self.performance_table.insertRow(row)

        self.performance_table.setItem(row, 0, QTableWidgetItem(result.pattern_name))
        self.performance_table.setItem(row, 1, QTableWidgetItem(f"{result.execution_time:.3f}"))
        self.performance_table.setItem(row, 2, QTableWidgetItem(f"{result.memory_usage:.1f}"))
        self.performance_table.setItem(row, 3, QTableWidgetItem(f"{result.cpu_usage:.1f}"))
        self.performance_table.setItem(row, 4, QTableWidgetItem(str(result.thread_count)))
        self.performance_table.setItem(row, 5, QTableWidgetItem(str(result.success_count)))
        self.performance_table.setItem(row, 6, QTableWidgetItem(str(result.error_count)))
        self.performance_table.setItem(row, 7, QTableWidgetItem(f"{result.throughput:.1f}"))

        # 调整列宽
        self.performance_table.resizeColumnsToContents()

    def _update_analysis(self):
        """更新分析报告"""
        results = self.benchmark.get_results()
        if not results:
            return

        analysis = "线程模式性能分析报告\n"
        analysis += "=" * 50 + "\n\n"

        # 性能排名
        sorted_results = sorted(results.values(), key=lambda x: x.throughput, reverse=True)

        analysis += "吞吐量排名（从高到低）:\n"
        analysis += "-" * 30 + "\n"
        for i, result in enumerate(sorted_results, 1):
            analysis += f"{i}. {result.pattern_name}: {result.throughput:.1f} 任务/s\n"

        analysis += "\n"

        # 内存使用分析
        analysis += "内存使用分析:\n"
        analysis += "-" * 20 + "\n"
        memory_sorted = sorted(results.values(), key=lambda x: x.memory_usage)
        for result in memory_sorted:
            analysis += f"{result.pattern_name}: {result.memory_usage:.1f} MB\n"

        analysis += "\n"

        # 执行时间分析
        analysis += "执行时间分析:\n"
        analysis += "-" * 20 + "\n"
        time_sorted = sorted(results.values(), key=lambda x: x.execution_time)
        for result in time_sorted:
            analysis += f"{result.pattern_name}: {result.execution_time:.3f} 秒\n"

        self.analysis_text.setText(analysis)

    def _generate_recommendations(self):
        """生成推荐建议"""
        results = self.benchmark.get_results()
        if not results:
            return

        recommendations = "线程模式选择建议\n"
        recommendations += "=" * 30 + "\n\n"

        # 找出最佳性能模式
        best_throughput = max(results.values(), key=lambda x: x.throughput)
        recommendations += f"⭐ **最高吞吐量**: {best_throughput.pattern_name}\n"
        recommendations += f"   适合: 需要处理大量短期任务的场景\n\n"

        # 找出最低内存使用模式
        best_memory = min(results.values(), key=lambda x: x.memory_usage)
        recommendations += f"💾 **最低内存使用**: {best_memory.pattern_name}\n"
        recommendations += f"   适合: 内存受限的环境\n\n"

        # 找出最快执行时间模式
        best_time = min(results.values(), key=lambda x: x.execution_time)
        recommendations += f"⚡ **最快执行**: {best_time.pattern_name}\n"
        recommendations += f"   适合: 对延迟敏感的任务\n\n"

        # 具体建议
        recommendations += "📋 **具体使用建议**:\n"
        recommendations += "• **继承QThread模式**: 适合简单任务，代码结构清晰\n"
        recommendations += "• **moveToThread模式**: 适合复杂任务，更好的资源管理\n"
        recommendations += "• **线程池模式**: 适合大量短期任务，资源利用率高\n"
        recommendations += "• **同步通信模式**: 适合需要实时反馈的场景\n"
        recommendations += "• **异步通信模式**: 适合高吞吐量，减少信号开销\n\n"

        # 性能优化建议
        recommendations += "🔧 **性能优化建议**:\n"
        recommendations += "• 根据任务类型选择合适的线程数（CPU核心数的1-2倍）\n"
        recommendations += "• 批量处理可以提高异步通信的效率\n"
        recommendations += "• 注意线程创建和销毁的开销\n"
        recommendations += "• 监控内存使用，避免内存泄漏\n"

        self.recommendation_text.setText(recommendations)

    def _add_log(self, message: str):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.benchmark_log.append(log_message)

        # 自动滚动到底部
        scrollbar = self.benchmark_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = PatternComparisonWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()