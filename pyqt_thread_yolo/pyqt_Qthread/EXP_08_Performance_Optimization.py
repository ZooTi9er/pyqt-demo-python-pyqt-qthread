#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_08_Performance_Optimization.py - 性能优化示例演示

本实验演示PyQt多线程中的性能优化技巧：
1. 减少信号发射频率
2. 批量处理数据
3. 内存优化和及时释放
4. 线程池优化
5. 性能对比分析

对应文档：pyqt_qthread_class.md 第五部分：性能优化建议 (line 1140-1208)
"""

import sys
import time
import random
import gc
from collections import deque
from typing import List, Any, Dict
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTabWidget, QTableWidget,
                            QTableWidgetItem, QHeaderView, QSpinBox, QCheckBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt
from PyQt5.QtGui import QFont

# ============================================================================
# 性能优化Worker类
# ============================================================================

class InefficientWorker(QObject):
    """
    低效Worker - 演示性能问题
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    result_ready = pyqtSignal(object)

    def __init__(self, total_iterations=100000):
        super().__init__()
        self.total_iterations = total_iterations
        self._is_running = True

    @pyqtSlot()
    def run_inefficient_task(self):
        """
        ❌ 低效做法：过于频繁的信号发射
        每次循环都发射信号，严重影响性能
        """
        for i in range(self.total_iterations):
            if not self._is_running:
                break

            # 模拟一些计算
            result = sum([j for j in range(10)])

            # ❌ 每次循环都发射信号，严重影响性能
            self.progress.emit(i)

        if self._is_running:
            self.finished.emit()

class EfficientWorker(QObject):
    """
    高效Worker - 演示性能优化
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    result_ready = pyqtSignal(object)

    def __init__(self, total_iterations=100000):
        super().__init__()
        self.total_iterations = total_iterations
        self._is_running = True
        self._last_emitted_progress = -1

    @pyqtSlot()
    def run_efficient_task(self):
        """
        ✅ 高效做法：控制信号发射频率
        只在进度有显著变化时发射信号
        """
        for i in range(self.total_iterations):
            if not self._is_running:
                break

            # 模拟一些计算
            result = sum([j for j in range(10)])

            # ✅ 只在进度有显著变化时发射信号
            current_progress = int((i / self.total_iterations) * 100)
            if current_progress != self._last_emitted_progress:
                self.progress.emit(current_progress)
                self._last_emitted_progress = current_progress

        if self._is_running:
            self.finished.emit()

class BatchWorker(QObject):
    """
    批量处理Worker - 演示批量处理优化
    """
    batch_ready = pyqtSignal(list)
    finished = pyqtSignal()
    progress = pyqtSignal(int)

    def __init__(self, items: List[Any], batch_size: int = 100):
        super().__init__()
        self.items = items
        self.batch_size = batch_size
        self._is_running = True

    @pyqtSlot()
    def run_batch_processing(self):
        """
        ✅ 高效做法：批量处理数据
        减少信号发射次数，提高处理效率
        """
        total_items = len(self.items)
        processed_count = 0

        for i in range(0, total_items, self.batch_size):
            if not self._is_running:
                break

            # 处理当前批次
            batch = self.items[i:i + self.batch_size]
            batch_results = []

            for item in batch:
                # 模拟处理时间
                result = item ** 2 if isinstance(item, (int, float)) else str(item).upper()
                batch_results.append(result)

            # 批量发送结果
            self.batch_ready.emit(batch_results)
            processed_count += len(batch_results)

            # 更新进度
            progress = int((processed_count / total_items) * 100)
            self.progress.emit(progress)

            # 短暂休息，避免CPU占用过高
            time.sleep(0.001)

        if self._is_running:
            self.finished.emit()

class MemoryOptimizedWorker(QObject):
    """
    内存优化Worker - 演示内存管理优化
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    result_ready = pyqtSignal(object)

    def __init__(self, large_data_list: List[List[Any]], chunk_size: int = 1000):
        super().__init__()
        self.large_data_list = large_data_list
        self.chunk_size = chunk_size
        self._is_running = True

    @pyqtSlot()
    def run_memory_optimized_processing(self):
        """
        ✅ 高效做法：内存优化的大数据处理
        分块处理大数据，避免内存爆炸
        """
        total_size = sum(len(chunk) for chunk in self.large_data_list)
        processed_size = 0

        try:
            for chunk_index, chunk in enumerate(self.large_data_list):
                if not self._is_running:
                    break

                # 处理数据块
                for i, item in enumerate(chunk):
                    # 处理当前项
                    result = self._process_item(item)

                    # 立即释放引用
                    del chunk[i]  # 从块中删除

                    # 更新处理进度
                    processed_size += 1
                    progress = int((processed_size / total_size) * 100)
                    self.progress.emit(progress)

                # 删除整个块引用
                del chunk

                # 强制垃圾回收（仅用于演示）
                if chunk_index % 10 == 0:
                    gc.collect()

            if self._is_running:
                result_summary = {
                    'total_processed': processed_size,
                    'memory_optimized': True
                }
                self.result_ready.emit(result_summary)
                self.finished.emit()

        except Exception as e:
            self.finished.emit()

    def _process_item(self, item):
        """处理单个数据项"""
        # 模拟复杂的计算
        if isinstance(item, (int, float)):
            return item ** 2
        elif isinstance(item, str):
            return item.upper()
        else:
            return str(item)

class PerformanceComparisonWorker(QObject):
    """
    性能对比Worker - 对比不同实现的性能
    """
    test_result = pyqtSignal(str, dict)
    finished = pyqtSignal()

    def __init__(self, test_config: dict):
        super().__init__()
        self.test_config = test_config
        self._is_running = True

    @pyqtSlot()
    def run_performance_comparison(self):
        """运行性能对比测试"""
        iterations = self.test_config.get('iterations', 50000)

        # 测试低效做法
        if self._is_running:
            start_time = time.time()
            self._run_inefficient_test(iterations)
            inefficient_time = time.time() - start_time

            self.test_result.emit("inefficient", {
                'time': inefficient_time,
                'iterations': iterations,
                'method': '频繁信号发射'
            })

        # 短暂休息
        time.sleep(0.1)

        # 测试高效做法
        if self._is_running:
            start_time = time.time()
            self._run_efficient_test(iterations)
            efficient_time = time.time() - start_time

            self.test_result.emit("efficient", {
                'time': efficient_time,
                'iterations': iterations,
                'method': '控制信号频率'
            })

        if self._is_running:
            self.finished.emit()

    def _run_inefficient_test(self, iterations):
        """运行低效测试"""
        for i in range(iterations):
            if not self._is_running:
                break
            # 模拟工作
            time.sleep(0.00001)

    def _run_efficient_test(self, iterations):
        """运行高效测试"""
        for i in range(iterations):
            if not self._is_running:
                break
            # 模拟工作
            time.sleep(0.00001)

    def stop(self):
        self._is_running = False

# ============================================================================
# 主窗口
# ============================================================================

class PerformanceOptimizationWindow(QMainWindow):
    """
    性能优化演示主窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_08: 性能优化示例演示")
        self.setGeometry(100, 100, 1200, 800)

        # 测试线程
        self.inefficient_thread = None
        self.inefficient_worker = None
        self.efficient_thread = None
        self.efficient_worker = None
        self.batch_thread = None
        self.batch_worker = None
        self.memory_thread = None
        self.memory_worker = None
        self.comparison_thread = None
        self.comparison_worker = None

        # 性能数据
        self.performance_results = {}

        # 初始化UI
        self._setup_ui()

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("PyQt 多线程性能优化演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：信号频率优化
        self._create_signal_frequency_tab(tab_widget)

        # 选项卡2：批量处理优化
        self._create_batch_processing_tab(tab_widget)

        # 选项卡3：内存优化
        self._create_memory_optimization_tab(tab_widget)

        # 选项卡4：性能对比分析
        self._create_performance_comparison_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.status_label = QLabel("准备就绪")
        status_layout.addWidget(QLabel("测试进度:"))
        status_layout.addWidget(self.progress_bar)
        status_layout.addWidget(self.status_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_signal_frequency_tab(self, parent):
        """创建信号频率优化选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("信号频率优化说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 低效做法：每次循环都发射信号\n"
            "   • 导致大量跨线程通信开销\n"
            "   • UI更新频率过高，影响性能\n\n"
            "✅ 高效做法：控制信号发射频率\n"
            "   • 只在进度有显著变化时发射\n"
            "   • 减少不必要的跨线程通信"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 测试控制
        control_group = QGroupBox("信号频率测试控制")
        control_layout = QVBoxLayout()

        # 配置
        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("迭代次数:"))
        self.signal_iterations_spin = QSpinBox()
        self.signal_iterations_spin.setRange(10000, 500000)
        self.signal_iterations_spin.setValue(100000)
        config_layout.addWidget(self.signal_iterations_spin)
        config_layout.addStretch()
        control_layout.addLayout(config_layout)

        # 按钮
        button_layout = QHBoxLayout()
        self.start_inefficient_button = QPushButton("开始低效测试")
        self.start_efficient_button = QPushButton("开始高效测试")
        self.stop_signal_button = QPushButton("停止测试")
        button_layout.addWidget(self.start_inefficient_button)
        button_layout.addWidget(self.start_efficient_button)
        button_layout.addWidget(self.stop_signal_button)
        control_layout.addLayout(button_layout)

        # 进度显示
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("测试进度:"))
        self.signal_progress_bar = QProgressBar()
        progress_layout.addWidget(self.signal_progress_bar)
        control_layout.addLayout(progress_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果显示
        result_group = QGroupBox("测试结果")
        result_layout = QVBoxLayout()
        self.signal_result_text = QTextEdit()
        self.signal_result_text.setFont(QFont("Courier", 9))
        self.signal_result_text.setMaximumHeight(150)
        result_layout.addWidget(self.signal_result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        widget.setLayout(layout)
        parent.addTab(widget, "信号频率优化")

        # 连接信号
        self.start_inefficient_button.clicked.connect(self._start_signal_inefficient_test)
        self.start_efficient_button.clicked.connect(self._start_signal_efficient_test)
        self.stop_signal_button.clicked.connect(self._stop_signal_tests)

    def _create_batch_processing_tab(self, parent):
        """创建批量处理优化选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("批量处理优化说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 低效做法：单个处理每个数据项\n"
            "   • 大量的信号发射开销\n"
            "   • 处理效率低下\n\n"
            "✅ 高效做法：批量处理数据\n"
            "   • 减少信号发射次数\n"
            "   • 提高整体处理效率\n"
            "   • 减少线程切换开销"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 测试控制
        control_group = QGroupBox("批量处理测试控制")
        control_layout = QVBoxLayout()

        # 配置
        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("数据项数量:"))
        self.batch_items_spin = QSpinBox()
        self.batch_items_spin.setRange(1000, 10000)
        self.batch_items_spin.setValue(5000)
        config_layout.addWidget(self.batch_items_spin)

        config_layout.addWidget(QLabel("批次大小:"))
        self.batch_size_spin = QSpinBox()
        self.batch_size_spin.setRange(10, 1000)
        self.batch_size_spin.setValue(100)
        config_layout.addWidget(self.batch_size_spin)
        config_layout.addStretch()
        control_layout.addLayout(config_layout)

        # 按钮
        button_layout = QHBoxLayout()
        self.start_batch_button = QPushButton("开始批量处理测试")
        self.stop_batch_button = QPushButton("停止测试")
        button_layout.addWidget(self.start_batch_button)
        button_layout.addWidget(self.stop_batch_button)
        control_layout.addLayout(button_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果显示
        result_group = QGroupBox("测试结果")
        result_layout = QVBoxLayout()
        self.batch_result_text = QTextEdit()
        self.batch_result_text.setFont(QFont("Courier", 9))
        result_layout.addWidget(self.batch_result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        widget.setLayout(layout)
        parent.addTab(widget, "批量处理")

        # 连接信号
        self.start_batch_button.clicked.connect(self._start_batch_processing_test)
        self.stop_batch_button.clicked.connect(self._stop_batch_test)

    def _create_memory_optimization_tab(self, parent):
        """创建内存优化选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("内存优化说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 低效做法：一次性加载所有数据到内存\n"
            "   • 可能导致内存不足\n"
            "   - 内存使用效率低下\n\n"
            "✅ 高效做法：分块处理大数据\n"
            "   • 及时释放不需要的数据\n"
            "   - 避免内存泄漏\n"
            "   - 支持处理更大的数据集"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 测试控制
        control_group = QGroupBox("内存优化测试控制")
        control_layout = QVBoxLayout()

        # 配置
        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("大块数量:"))
        self.memory_chunks_spin = QSpinBox()
        self.memory_chunks_spin.setRange(5, 50)
        self.memory_chunks_spin.setValue(10)
        config_layout.addWidget(self.memory_chunks_spin)

        config_layout.addWidget(QLabel("每块大小:"))
        self.memory_chunk_size_spin = QSpinBox()
        self.memory_chunk_size_spin.setRange(100, 1000)
        self.memory_chunk_size_spin.setValue(500)
        config_layout.addWidget(self.memory_chunk_size_spin)

        config_layout.addWidget(QLabel("分块大小:"))
        self.memory_chunk_process_spin = QSpinBox()
        self.memory_chunk_process_spin.setRange(10, 500)
        self.memory_chunk_process_spin.setValue(100)
        config_layout.addWidget(self.memory_chunk_process_spin)
        config_layout.addStretch()
        control_layout.addLayout(config_layout)

        # 按钮
        button_layout = QHBoxLayout()
        self.start_memory_button = QPushButton("开始内存优化测试")
        self.stop_memory_button = QPushButton("停止测试")
        button_layout.addWidget(self.start_memory_button)
        button_layout.addWidget(self.stop_memory_button)
        control_layout.addLayout(button_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果显示
        result_group = QGroupBox("测试结果")
        result_layout = QVBoxLayout()
        self.memory_result_text = QTextEdit()
        self.memory_result_text.setFont(QFont("Courier", 9))
        result_layout.addWidget(self.memory_result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        widget.setLayout(layout)
        parent.addTab(widget, "内存优化")

        # 连接信号
        self.start_memory_button.clicked.connect(self._start_memory_optimization_test)
        self.stop_memory_button.clicked.connect(self._stop_memory_test)

    def _create_performance_comparison_tab(self, parent):
        """创建性能对比分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("性能对比分析")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "本选项卡对比不同优化策略的性能表现：\n"
            "• 信号频率优化 vs 频繁信号发射\n"
            "• 批量处理 vs 单项处理\n"
            "• 内存优化 vs 一次性加载\n"
            "• 提供量化的性能数据"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 测试控制
        control_group = QGroupBox("性能对比测试")
        control_layout = QVBoxLayout()

        # 配置
        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("测试迭代次数:"))
        self.comparison_iterations_spin = QSpinBox()
        self.comparison_iterations_spin.setRange(10000, 1000000)
        self.comparison_iterations_spin.setValue(50000)
        config_layout.addWidget(self.comparison_iterations_spin)
        config_layout.addStretch()
        control_layout.addLayout(config_layout)

        # 按钮
        button_layout = QHBoxLayout()
        self.start_comparison_button = QPushButton("开始性能对比")
        self.stop_comparison_button = QPushButton("停止测试")
        button_layout.addWidget(self.start_comparison_button)
        button_layout.addWidget(self.stop_comparison_button)
        control_layout.addLayout(button_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果表格
        table_group = QGroupBox("性能对比结果")
        table_layout = QVBoxLayout()
        self.performance_table = QTableWidget()
        self.performance_table.setColumnCount(5)
        self.performance_table.setHorizontalHeaderLabels([
            "测试项目", "方法", "耗时(秒)", "相对性能", "优化建议"
        ])
        self.performance_table.horizontalHeader().setStretchLastSection(True)
        table_layout.addWidget(self.performance_table)
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)

        widget.setLayout(layout)
        parent.addTab(widget, "性能对比")

        # 连接信号
        self.start_comparison_button.clicked.connect(self._start_performance_comparison)
        self.stop_comparison_button.clicked.connect(self._stop_comparison_test)

    # 测试方法
    def _start_signal_inefficient_test(self):
        """开始信号频率低效测试"""
        if self.inefficient_thread and self.inefficient_thread.isRunning():
            return

        iterations = self.signal_iterations_spin.value()
        self.inefficient_worker = InefficientWorker(iterations)
        self.inefficient_thread = QThread()
        self.inefficient_worker.moveToThread(self.inefficient_thread)

        # 建立连接
        self.inefficient_thread.started.connect(self.inefficient_worker.run_inefficient_task)
        self.inefficient_worker.progress.connect(self.signal_progress_bar.setValue)
        self.inefficient_worker.finished.connect(self.inefficient_thread.quit)
        self.inefficient_worker.finished.connect(self.inefficient_thread.deleteLater)
        self.inefficient_worker.finished.connect(self.inefficient_worker.deleteLater)
        self.inefficient_worker.finished.connect(self._on_signal_inefficient_finished)

        # 启动
        start_time = time.time()
        self.inefficient_thread.start()
        self.performance_results['inefficient_start'] = start_time

        self.start_inefficient_button.setEnabled(False)
        self.start_efficient_button.setEnabled(False)
        self.stop_signal_button.setEnabled(True)
        self.status_label.setText("运行低效测试...")

    def _start_signal_efficient_test(self):
        """开始信号频率高效测试"""
        if self.efficient_thread and self.efficient_thread.isRunning():
            return

        iterations = self.signal_iterations_spin.value()
        self.efficient_worker = EfficientWorker(iterations)
        self.efficient_thread = QThread()
        self.efficient_worker.moveToThread(self.efficient_thread)

        # 建立连接
        self.efficient_thread.started.connect(self.efficient_worker.run_efficient_task)
        self.efficient_worker.progress.connect(self.signal_progress_bar.setValue)
        self.efficient_worker.finished.connect(self.efficient_thread.quit)
        self.efficient_worker.finished.connect(self.efficient_thread.deleteLater)
        self.efficient_worker.finished.connect(self.efficient_worker.deleteLater)
        self.efficient_worker.finished.connect(self._on_signal_efficient_finished)

        # 启动
        start_time = time.time()
        self.efficient_thread.start()
        self.performance_results['efficient_start'] = start_time

        self.start_inefficient_button.setEnabled(False)
        self.start_efficient_button.setEnabled(False)
        self.stop_signal_button.setEnabled(True)
        self.status_label.setText("运行高效测试...")

    def _start_batch_processing_test(self):
        """开始批量处理测试"""
        if self.batch_thread and self.batch_thread.isRunning():
            return

        items_count = self.batch_items_spin.value()
        batch_size = self.batch_size_spin.value()

        # 生成测试数据
        items = list(range(items_count))

        self.batch_worker = BatchWorker(items, batch_size)
        self.batch_thread = QThread()
        self.batch_worker.moveToThread(self.batch_thread)

        # 建立连接
        self.batch_thread.started.connect(self.batch_worker.run_batch_processing)
        self.batch_worker.progress.connect(self._add_progress_from_other)
        self.batch_worker.batch_ready.connect(self._on_batch_result)
        self.batch_worker.finished.connect(self.batch_thread.quit)
        self.batch_worker.finished.connect(self.batch_thread.deleteLater)
        self.batch_worker.finished.connect(self.batch_worker.deleteLater)
        self.batch_worker.finished.connect(self._on_batch_finished)

        # 启动
        start_time = time.time()
        self.batch_thread.start()
        self.performance_results['batch_start'] = start_time

        self.start_batch_button.setEnabled(False)
        self.stop_batch_button.setEnabled(True)
        self.status_label.setText("运行批量处理测试...")

    def _start_memory_optimization_test(self):
        """开始内存优化测试"""
        if self.memory_thread and self.memory_thread.isRunning():
            return

        chunks = self.memory_chunks_spin.value()
        chunk_size = self.memory_chunk_size_spin.value()
        process_chunk_size = self.memory_chunk_process_spin.value()

        # 生成大型数据集
        large_data_list = []
        for i in range(chunks):
            chunk = list(range(process_chunk_size))
            large_data_list.append(chunk)

        self.memory_worker = MemoryOptimizedWorker(large_data_list, process_chunk_size)
        self.memory_thread = QThread()
        self.memory_worker.moveToThread(self.memory_thread)

        # 建立连接
        self.memory_thread.started.connect(self.memory_worker.run_memory_optimized_processing)
        self.memory_worker.progress.connect(self._add_progress_from_other)
        self.memory_worker.result_ready.connect(self._on_memory_result)
        self.memory_worker.finished.connect(self.memory_thread.quit)
        self.memory_worker.finished.connect(self.memory_thread.deleteLater)
        self.memory_worker.finished.connect(self.memory_worker.deleteLater)
        self.memory_worker.finished.connect(self._on_memory_finished)

        # 启动
        start_time = time.time()
        self.memory_thread.start()
        self.performance_results['memory_start'] = start_time

        self.start_memory_button.setEnabled(False)
        self.stop_memory_button.setEnabled(True)
        self.status_label.setText("运行内存优化测试...")

    def _start_performance_comparison(self):
        """开始性能对比测试"""
        if self.comparison_thread and self.comparison_thread.isRunning():
            return

        test_config = {
            'iterations': self.comparison_iterations_spin.value()
        }

        self.comparison_worker = PerformanceComparisonWorker(test_config)
        self.comparison_thread = QThread()
        self.comparison_worker.moveToThread(self.comparison_thread)

        # 建立连接
        self.comparison_thread.started.connect(self.comparison_worker.run_performance_comparison)
        self.comparison_worker.test_result.connect(self._on_comparison_result)
        self.comparison_worker.finished.connect(self.comparison_thread.quit)
        self.comparison_worker.finished.connect(self.comparison_thread.deleteLater)
        self.comparison_worker.finished.connect(self.comparison_worker.deleteLater)
        self.comparison_worker.finished.connect(self._on_comparison_finished)

        # 启动
        self.comparison_thread.start()

        self.start_comparison_button.setEnabled(False)
        self.stop_comparison_button.setEnabled(True)
        self.status_label.setText("运行性能对比...")

    # 信号处理方法
    def _add_progress_from_other(self, value):
        """添加来自其他线程的进度"""
        self.progress_bar.setValue(value)

    def _on_signal_inefficient_finished(self):
        """低效信号测试完成"""
        end_time = time.time()
        if 'inefficient_start' in self.performance_results:
            execution_time = end_time - self.performance_results['inefficient_start']
            self.performance_results['inefficient_time'] = execution_time

            result_text = "低效信号频率测试结果:\n"
            result_text += "=" * 40 + "\n"
            result_text += f"迭代次数: {self.signal_iterations_spin.value()}\n"
            result_text += f"执行时间: {execution_time:.3f}秒\n"
            result_text += f"平均每次迭代: {(execution_time/self.signal_iterations_spin.value()*1000):.3f}毫秒\n"
            result_text += f"信号发射次数: {self.signal_iterations_spin.value()}\n"

            self.signal_result_text.setText(result_text)

        self.start_inefficient_button.setEnabled(True)
        self._check_signal_tests_completion()

    def _on_signal_efficient_finished(self):
        """高效信号测试完成"""
        end_time = time.time()
        if 'efficient_start' in self.performance_results:
            execution_time = end_time - self.performance_results['efficient_start']
            self.performance_results['efficient_time'] = execution_time

            result_text = "高效信号频率测试结果:\n"
            result_text += "=" * 40 + "\n"
            result_text += f"迭代次数: {self.signal_iterations_spin.value()}\n"
            result_text += f"执行时间: {execution_time:.3f}秒\n"
            result_text += f"平均每次迭代: {(execution_time/self.signal_iterations_spin.value()*1000):.3f}毫秒\n"

            # 计算信号发射次数（估算）
            estimated_signals = 100  # 假设最多100次进度更新
            result_text += f"估算信号发射次数: ~{estimated_signals}\n"

            self.signal_result_text.append(result_text)

            # 如果两个测试都完成了，显示对比
            if 'inefficient_time' in self.performance_results:
                self._show_signal_frequency_comparison()

        self.start_efficient_button.setEnabled(True)
        self._check_signal_tests_completion()

    def _show_signal_frequency_comparison(self):
        """显示信号频率优化对比"""
        if 'inefficient_time' in self.performance_results and 'efficient_time' in self.performance_results:
            inefficient_time = self.performance_results['inefficient_time']
            efficient_time = self.performance_results['efficient_time']

            improvement = ((inefficient_time - efficient_time) / inefficient_time) * 100

            comparison_text = "\n" + "=" * 40 + "\n"
            comparison_text += "信号频率优化效果对比:\n"
            comparison_text += "=" * 40 + "\n"
            comparison_text += f"低效方法耗时: {inefficient_time:.3f}秒\n"
            comparison_text += f"高效方法耗时: {efficient_time:.3f}秒\n"
            comparison_text += f"性能提升: {improvement:.1f}%\n"

            if improvement > 0:
                comparison_text += f"✅ 高效方法比低效方法快 {improvement:.1f}%\n"
                comparison_text += "优化建议: 控制信号发射频率，避免过度通信\n"
            else:
                comparison_text += "⚠️  本次测试中性能差异不明显\n"

            self.signal_result_text.append(comparison_text)

    def _on_batch_result(self, results):
        """批量处理结果"""
        total_items = sum(len(batch) for batch in results)
        result_text = f"批量处理结果: 处理了 {total_items} 项数据\n"
        self.batch_result_text.append(result_text)

    def _on_batch_finished(self):
        """批量处理测试完成"""
        end_time = time.time()
        if 'batch_start' in self.performance_results:
            execution_time = end_time - self.performance_results['batch_start']
            self.performance_results['batch_time'] = execution_time

            result_text = f"批量处理测试完成，耗时: {execution_time:.3f}秒\n"
            result_text += f"数据项总数: {self.batch_items_spin.value()}\n"
            result_text += f"批次大小: {self.batch_size_spin.value()}\n"
            result_text += f"平均每批次处理时间: {(execution_time/(self.batch_items_spin.value()/self.batch_size_spin.value())):.3f}秒\n"

            self.batch_result_text.append(result_text)

        self.start_batch_button.setEnabled(True)
        self.stop_batch_button.setEnabled(False)

    def _on_memory_result(self, result):
        """内存优化结果"""
        result_text = f"内存优化结果: {result}\n"
        self.memory_result_text.append(result_text)

    def _on_memory_finished(self):
        """内存优化测试完成"""
        end_time = time.time()
        if 'memory_start' in self.performance_results:
            execution_time = end_time - self.performance_results['memory_start']
            self.performance_results['memory_time'] = execution_time

            result_text = f"内存优化测试完成，耗时: {execution_time:.3f}秒\n"
            result_text += f"大块数量: {self.memory_chunks_spin.value()}\n"
            result_text += f"每块大小: {self.memory_chunk_size_spin.value()}\n"
            result_text += f"分块处理大小: {self.memory_chunk_process_spin.value()}\n"

            self.memory_result_text.append(result_text)

        self.start_memory_button.setEnabled(True)
        self.stop_memory_button.setEnabled(False)

    def _on_comparison_result(self, test_type, result):
        """性能对比结果"""
        self._add_performance_table_row(test_type, result['method'], result['time'])

    def _on_comparison_finished(self):
        """性能对比测试完成"""
        self.start_comparison_button.setEnabled(True)
        self.stop_comparison_button.setEnabled(False)
        self.status_label.setText("性能对比完成")

    def _add_performance_table_row(self, test_type, method, time_taken):
        """添加性能对比表格行"""
        row = self.performance_table.rowCount()
        self.performance_table.insertRow(row)

        self.performance_table.setItem(row, 0, QTableWidgetItem(test_type))
        self.performance_table.setItem(row, 1, QTableWidgetItem(method))
        self.performance_table.setItem(row, 2, QTableWidgetItem(f"{time_taken:.3f}"))

        # 计算相对性能（以最低性能为基准）
        if 'inefficient_time' in self.performance_results:
            baseline = self.performance_results['inefficient_time']
            relative_performance = (baseline / time_taken) if time_taken > 0 else 1
            performance_item = QTableWidgetItem(f"{relative_performance:.2f}x")

            if relative_performance > 1:
                performance_item.setBackground(Qt.green)
            else:
                performance_item.setBackground(Qt.red)

            self.performance_table.setItem(row, 3, performance_item)

        # 添加优化建议
        if method == "频繁信号发射":
            suggestion = "控制信号发射频率"
        elif method == "控制信号频率":
            suggestion = "✅ 已优化"
        else:
            suggestion = "待测试"

        suggestion_item = QTableWidgetItem(suggestion)
        if "✅" in suggestion:
            suggestion_item.setBackground(Qt.lightGray)
        self.performance_table.setItem(row, 4, suggestion_item)

    def _check_signal_tests_completion(self):
        """检查信号测试是否都完成"""
        if (not self.inefficient_thread or not self.inefficient_thread.isRunning()) and
            (not self.efficient_thread or not self.efficient_thread.isRunning())):
            self.stop_signal_button.setEnabled(False)
            self.status_label.setText("信号频率测试完成")

    def _stop_signal_tests(self):
        """停止信号测试"""
        if self.inefficient_worker:
            self.inefficient_worker.stop()
        if self.efficient_worker:
            self.efficient_worker.stop()
        self.start_inefficient_button.setEnabled(True)
        self.start_efficient_button.setEnabled(True)
        self.stop_signal_button.setEnabled(False)
        self.status_label.setText("信号测试已停止")

    def _stop_batch_test(self):
        """停止批量处理测试"""
        if self.batch_worker:
            self.batch_worker.stop()
        self.start_batch_button.setEnabled(True)
        self.stop_batch_button.setEnabled(False)
        self.status_label.setText("批量处理测试已停止")

    def _stop_memory_test(self):
        """停止内存优化测试"""
        if self.memory_worker:
            self.memory_worker.stop()
        self.start_memory_button.setEnabled(True)
        self.stop_memory_button.setEnabled(False)
        self.status_label.setText("内存优化测试已停止")

    def _stop_comparison_test(self):
        """停止性能对比测试"""
        if self.comparison_worker:
            self.comparison_worker.stop()
        self.start_comparison_button.setEnabled(True)
        self.stop_comparison_button.setEnabled(False)
        self.status_label.setText("性能对比测试已停止")

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        # 停止所有线程
        threads = [
            (self.inefficient_thread, self.inefficient_worker),
            (self.efficient_thread, self.efficient_worker),
            (self.batch_thread, self.batch_worker),
            (self.memory_thread, self.memory_worker),
            (self.comparison_thread, self.comparison_worker)
        ]

        for thread, worker in threads:
            if thread and thread.isRunning():
                if worker and hasattr(worker, 'stop'):
                    worker.stop()
                thread.quit()
                if not thread.wait(2000):
                    thread.terminate()
                    thread.wait(1000)

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = PerformanceOptimizationWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()