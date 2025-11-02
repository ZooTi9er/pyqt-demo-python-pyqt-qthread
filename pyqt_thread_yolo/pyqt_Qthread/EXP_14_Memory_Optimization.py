#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_14_Memory_Optimization.py - 内存优化技术实验

本实验演示多线程环境下的内存优化技术：
1. 内存泄漏检测和预防
2. 对象生命周期管理
3. 内存池和对象池技术
4. 缓存策略优化
5. 大数据内存管理

对应文档：pyqt_qthread_class.md 第八部分：性能优化与调试 (line 1546-1630)
"""

import sys
import time
import gc
import weakref
import psutil
from typing import Dict, List, Optional, Any, Callable, Set
from dataclasses import dataclass
from collections import deque
import threading
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QLineEdit, QSplitter, QComboBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont

class MemoryMonitor:
    """内存监控器"""
    def __init__(self):
        self.process = psutil.Process()
        self.baseline_memory = self.get_memory_usage()

    def get_memory_usage(self) -> float:
        """获取当前内存使用量（MB）"""
        return self.process.memory_info().rss / 1024 / 1024

    def get_memory_increase(self) -> float:
        """获取相对于基线的内存增长量（MB）"""
        return self.get_memory_usage() - self.baseline_memory

    def get_memory_info(self) -> dict:
        """获取详细内存信息"""
        memory_info = self.process.memory_info()
        memory_percent = self.process.memory_percent()

        return {
            'rss': memory_info.rss / 1024 / 1024,  # 物理内存
            'vms': memory_info.vms / 1024 / 1024,  # 虚拟内存
            'percent': memory_percent,
            'increase': self.get_memory_increase()
        }

class ObjectPool:
    """对象池 - 重用对象以减少内存分配"""
    def __init__(self, object_class: type, initial_size: int = 10, max_size: int = 100):
        self.object_class = object_class
        self.max_size = max_size
        self.pool = deque()
        self.created_count = 0
        self.reused_count = 0
        self._mutex = threading.Lock()

        # 预创建对象
        for _ in range(initial_size):
            obj = object_class()
            self.pool.append(obj)
            self.created_count += 1

    def acquire(self) -> Any:
        """获取对象"""
        with self._mutex:
            if self.pool:
                obj = self.pool.popleft()
                self.reused_count += 1
                return obj
            else:
                obj = self.object_class()
                self.created_count += 1
                return obj

    def release(self, obj: Any):
        """释放对象"""
        with self._mutex:
            if len(self.pool) < self.max_size:
                # 重置对象状态（如果有reset方法）
                if hasattr(obj, 'reset'):
                    obj.reset()
                self.pool.append(obj)

    def get_stats(self) -> dict:
        """获取统计信息"""
        with self._mutex:
            return {
                'pool_size': len(self.pool),
                'created_count': self.created_count,
                'reused_count': self.reused_count,
                'reuse_rate': self.reused_count / (self.created_count + self.reused_count) if (self.created_count + self.reused_count) > 0 else 0
            }

class DataProcessor:
    """数据处理器 - 可重用的对象"""
    def __init__(self):
        self.data = None
        self.result = None

    def process(self, data: List[float]) -> float:
        """处理数据"""
        self.data = data
        self.result = sum(data) / len(data) if data else 0
        return self.result

    def reset(self):
        """重置对象状态"""
        self.data = None
        self.result = None

class MemoryLeakWorker(QObject):
    """
    内存泄漏演示Worker - 故意造成内存泄漏
    """
    progress = pyqtSignal(int)
    memory_info = pyqtSignal(dict)
    finished = pyqtSignal()
    warning = pyqtSignal(str)

    def __init__(self, leak_type: str = "list_growth"):
        super().__init__()
        self.leak_type = leak_type
        self._is_running = False
        self.memory_monitor = MemoryMonitor()

        # 故意创建会泄漏的数据结构
        self.leaky_data = []
        self.leaky_dict = {}
        self.circular_references = []

    @pyqtSlot()
    def start_leaking(self):
        """开始内存泄漏"""
        self._is_running = True
        iteration = 0

        while self._is_running:
            try:
                if self.leak_type == "list_growth":
                    self._leak_via_list()
                elif self.leak_type == "dict_growth":
                    self._leak_via_dict()
                elif self.leak_type == "circular_ref":
                    self._leak_via_circular_references()
                elif self.leak_type == "unbounded_cache":
                    self._leak_via_cache()

                iteration += 1

                # 发送进度和内存信息
                if iteration % 10 == 0:
                    progress = min(100, iteration // 10)
                    self.progress.emit(progress)
                    memory_info = self.memory_monitor.get_memory_info()
                    self.memory_info.emit(memory_info)

                    # 内存警告
                    if memory_info['increase'] > 100:  # 超过100MB增长
                        self.warning.emit(f"内存增长过多: {memory_info['increase']:.1f}MB")

                time.sleep(0.1)

            except MemoryError:
                self.warning.emit("内存不足！停止测试")
                break

        self.finished.emit()

    def _leak_via_list(self):
        """通过列表增长造成内存泄漏"""
        # 每次迭代添加大量数据到列表
        large_data = [i for i in range(10000)]
        self.leaky_data.extend(large_data)

    def _leak_via_dict(self):
        """通过字典增长造成内存泄漏"""
        # 每次迭代添加大量键值对
        for i in range(1000):
            key = f"key_{time.time()}_{i}"
            value = list(range(100))
            self.leaky_dict[key] = value

    def _leak_via_circular_references(self):
        """通过循环引用造成内存泄漏"""
        class Node:
            def __init__(self, value):
                self.value = value
                self.parent = None
                self.children = []

            def add_child(self, child):
                child.parent = self
                self.children.append(child)

        # 创建循环引用
        node_a = Node(time.time())
        node_b = Node(time.time())
        node_c = Node(time.time())

        node_a.add_child(node_b)
        node_b.add_child(node_c)
        node_c.add_child(node_a)  # 创建循环引用

        self.circular_references.append((node_a, node_b, node_c))

    def _leak_via_cache(self):
        """通过无界缓存造成内存泄漏"""
        # 模拟无界增长的缓存
        import random
        cache_key = f"cache_{time.time()}_{random.random()}"
        cache_value = {
            'data': list(range(1000)),
            'metadata': {'timestamp': time.time(), 'size': 1000},
            'large_payload': 'x' * 1000
        }

        # 全局缓存（模拟）
        if not hasattr(self, '_global_cache'):
            self._global_cache = {}

        self._global_cache[cache_key] = cache_value

    def stop_leaking(self):
        """停止内存泄漏"""
        self._is_running = False

    def get_memory_stats(self) -> dict:
        """获取内存统计"""
        return {
            'leaky_data_size': len(self.leaky_data),
            'leaky_dict_size': len(self.leaky_dict),
            'circular_refs_size': len(self.circular_references),
            'global_cache_size': len(getattr(self, '_global_cache', {}))
        }

class MemoryOptimizedWorker(QObject):
    """
    内存优化Worker - 展示内存优化技术
    """
    progress = pyqtSignal(int)
    memory_info = pyqtSignal(dict)
    optimization_stats = pyqtSignal(dict)
    finished = pyqtSignal()

    def __init__(self, optimization_type: str = "object_pool"):
        super().__init__()
        self.optimization_type = optimization_type
        self._is_running = False
        self.memory_monitor = MemoryMonitor()

        # 优化组件
        self.object_pool = ObjectPool(DataProcessor, initial_size=20, max_size=100)
        self.processed_data = deque(maxlen=1000)  # 限制大小的缓存
        self.weak_refs = []  # 弱引用

    @pyqtSlot()
    def start_optimized_processing(self):
        """开始优化的处理"""
        self._is_running = True
        iteration = 0

        while self._is_running:
            try:
                if self.optimization_type == "object_pool":
                    self._process_with_object_pool()
                elif self.optimization_type == "weak_refs":
                    self._process_with_weak_refs()
                elif self.optimization_type == "bounded_cache":
                    self._process_with_bounded_cache()
                elif self.optimization_type == "generator":
                    self._process_with_generator()

                iteration += 1

                # 定期发送信息
                if iteration % 10 == 0:
                    progress = min(100, iteration // 10)
                    self.progress.emit(progress)
                    memory_info = self.memory_monitor.get_memory_info()
                    self.memory_info.emit(memory_info)

                    # 发送优化统计
                    stats = self.get_optimization_stats()
                    self.optimization_stats.emit(stats)

                time.sleep(0.1)

            except Exception as e:
                print(f"处理错误: {e}")
                break

        self.finished.emit()

    def _process_with_object_pool(self):
        """使用对象池处理"""
        # 从对象池获取处理器
        processor = self.object_pool.acquire()

        # 生成测试数据
        data = [i * 0.1 for i in range(100)]

        # 处理数据
        result = processor.process(data)
        self.processed_data.append(result)

        # 释放对象回池中
        self.object_pool.release(processor)

    def _process_with_weak_refs(self):
        """使用弱引用处理"""
        # 创建临时对象
        temp_data = [i for i in range(1000)]

        # 创建弱引用而不是强引用
        weak_ref = weakref.ref(temp_data)
        self.weak_refs.append(weak_ref)

        # 处理数据
        result = sum(temp_data) / len(temp_data) if temp_data else 0
        self.processed_data.append(result)

        # 临时对象会在函数结束时自动清理
        del temp_data

    def _process_with_bounded_cache(self):
        """使用有界缓存处理"""
        # 生成数据
        data = [i * 0.1 for i in range(50)]
        result = sum(data) / len(data)

        # 使用有界大小的deque
        self.processed_data.append(result)

        # 如果缓存满了，旧数据会自动被丢弃
        if len(self.processed_data) >= 1000:
            # 强制垃圾回收
            gc.collect()

    def _process_with_generator(self):
        """使用生成器处理"""
        # 使用生成器而不是列表
        def data_generator():
            for i in range(100):
                yield i * 0.1

        # 流式处理
        total = 0
        count = 0
        for value in data_generator():
            total += value
            count += 1

        result = total / count if count > 0 else 0
        self.processed_data.append(result)

    def stop_processing(self):
        """停止处理"""
        self._is_running = False

    def get_optimization_stats(self) -> dict:
        """获取优化统计"""
        stats = {
            'cache_size': len(self.processed_data),
            'weak_refs_count': len(self.weak_refs),
        }

        if self.optimization_type == "object_pool":
            stats.update(self.object_pool.get_stats())

        return stats

class GarbageCollectorWorker(QObject):
    """
    垃圾回收Worker - 演示垃圾回收机制
    """
    gc_stats = pyqtSignal(dict)
    memory_info = pyqtSignal(dict)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._is_running = False
        self.memory_monitor = MemoryMonitor()

    @pyqtSlot()
    def start_gc_demo(self):
        """开始垃圾回收演示"""
        self._is_running = True

        # 记录初始状态
        initial_memory = self.memory_monitor.get_memory_usage()
        gc.collect()  # 强制垃圾回收
        initial_objects = len(gc.get_objects())

        while self._is_running:
            try:
                # 创建大量临时对象
                self._create_temp_objects()

                # 获取垃圾回收统计
                gc_stats = gc.get_stats()
                memory_info = self.memory_monitor.get_memory_info()

                self.gc_stats.emit({
                    'collections': gc_stats,
                    'object_count': len(gc.get_objects()),
                    'initial_objects': initial_objects,
                    'memory_increase': memory_info['increase']
                })

                self.memory_info.emit(memory_info)

                time.sleep(1)

            except Exception as e:
                print(f"垃圾回收演示错误: {e}")
                break

        self.finished.emit()

    def _create_temp_objects(self):
        """创建临时对象"""
        # 创建大量临时对象
        temp_list = []
        for i in range(10000):
            temp_list.append({
                'id': i,
                'data': list(range(10)),
                'timestamp': time.time()
            })

        # 对象会在函数结束时被回收
        # 但循环引用可能会阻止回收
        for i in range(0, len(temp_list) - 1, 2):
            temp_list[i]['next'] = temp_list[i + 1]
            temp_list[i + 1]['prev'] = temp_list[i]

        # 删除引用，让垃圾回收器工作
        del temp_list

    def stop_gc_demo(self):
        """停止垃圾回收演示"""
        self._is_running = False

class MemoryOptimizationWindow(QMainWindow):
    """
    内存优化技术演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_14: 内存优化技术实验")
        self.setGeometry(100, 100, 1400, 900)

        # Worker管理
        self.current_worker = None
        self.current_thread = None

        # 内存监控器
        self.memory_monitor = MemoryMonitor()

        # 初始化UI
        self._setup_ui()

        # 设置定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_memory_display)
        self.update_timer.start(1000)  # 每秒更新一次

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("内存优化技术实验")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：内存泄漏演示
        self._create_memory_leak_tab(tab_widget)

        # 选项卡2：优化技术
        self._create_optimization_tab(tab_widget)

        # 选项卡3：垃圾回收
        self._create_garbage_collection_tab(tab_widget)

        # 选项卡4：内存监控
        self._create_memory_monitor_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        self.memory_progress = QProgressBar()
        self.memory_progress.setRange(0, 1000)  # 0-1000MB
        status_layout.addWidget(QLabel("状态:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(QLabel("内存使用:"))
        status_layout.addWidget(self.memory_progress)
        self.memory_label = QLabel("0 MB")
        status_layout.addWidget(self.memory_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_memory_leak_tab(self, parent):
        """创建内存泄漏演示选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 泄漏类型选择
        leak_group = QGroupBox("内存泄漏类型")
        leak_layout = QVBoxLayout()

        self.leak_type_combo = QComboBox()
        self.leak_type_combo.addItems([
            "列表增长泄漏",
            "字典增长泄漏",
            "循环引用泄漏",
            "无界缓存泄漏"
        ])
        leak_layout.addWidget(QLabel("选择泄漏类型:"))
        leak_layout.addWidget(self.leak_type_combo)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.start_leak_button = QPushButton("开始泄漏")
        self.stop_leak_button = QPushButton("停止泄漏")
        button_layout.addWidget(self.start_leak_button)
        button_layout.addWidget(self.stop_leak_button)
        button_layout.addStretch()

        leak_layout.addLayout(button_layout)
        leak_group.setLayout(leak_layout)
        layout.addWidget(leak_group)

        # 泄漏统计
        stats_group = QGroupBox("泄漏统计")
        stats_layout = QVBoxLayout()
        self.leak_stats_table = QTableWidget()
        self.leak_stats_table.setColumnCount(2)
        self.leak_stats_table.setHorizontalHeaderLabels(["指标", "值"])
        stats_layout.addWidget(self.leak_stats_table)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # 警告日志
        warning_group = QGroupBox("内存警告")
        warning_layout = QVBoxLayout()
        self.leak_warning_log = QTextEdit()
        self.leak_warning_log.setFont(QFont("Courier", 9))
        self.leak_warning_log.setMaximumHeight(150)
        warning_layout.addWidget(self.leak_warning_log)
        warning_group.setLayout(warning_layout)
        layout.addWidget(warning_group)

        widget.setLayout(layout)
        parent.addTab(widget, "内存泄漏演示")

        # 连接信号
        self.start_leak_button.clicked.connect(self._start_memory_leak)
        self.stop_leak_button.clicked.connect(self._stop_memory_leak)

    def _create_optimization_tab(self, parent):
        """创建优化技术选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 优化类型选择
        opt_group = QGroupBox("内存优化技术")
        opt_layout = QVBoxLayout()

        self.opt_type_combo = QComboBox()
        self.opt_type_combo.addItems([
            "对象池技术",
            "弱引用技术",
            "有界缓存",
            "生成器优化"
        ])
        opt_layout.addWidget(QLabel("选择优化技术:"))
        opt_layout.addWidget(self.opt_type_combo)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.start_opt_button = QPushButton("开始优化测试")
        self.stop_opt_button = QPushButton("停止测试")
        button_layout.addWidget(self.start_opt_button)
        button_layout.addWidget(self.stop_opt_button)
        button_layout.addStretch()

        opt_layout.addLayout(button_layout)
        opt_group.setLayout(opt_layout)
        layout.addWidget(opt_group)

        # 优化统计
        stats_group = QGroupBox("优化统计")
        stats_layout = QVBoxLayout()
        self.opt_stats_table = QTableWidget()
        self.opt_stats_table.setColumnCount(2)
        self.opt_stats_table.setHorizontalHeaderLabels(["指标", "值"])
        stats_layout.addWidget(self.opt_stats_table)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "内存优化技术")

        # 连接信号
        self.start_opt_button.clicked.connect(self._start_optimization_test)
        self.stop_opt_button.clicked.connect(self._stop_optimization_test)

    def _create_garbage_collection_tab(self, parent):
        """创建垃圾回收选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 垃圾回收控制
        gc_group = QGroupBox("垃圾回收控制")
        gc_layout = QVBoxLayout()

        # GC设置
        gc_settings_layout = QHBoxLayout()
        gc_settings_layout.addWidget(QLabel("GC阈值:"))
        self.gc_threshold_spin = QSpinBox()
        self.gc_threshold_spin.setRange(0, 1000)
        self.gc_threshold_spin.setValue(700)
        gc_settings_layout.addWidget(self.gc_threshold_spin)

        self.set_gc_threshold_button = QPushButton("设置阈值")
        gc_settings_layout.addWidget(self.set_gc_threshold_button)
        gc_settings_layout.addStretch()

        gc_layout.addLayout(gc_settings_layout)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.start_gc_button = QPushButton("开始GC演示")
        self.stop_gc_button = QPushButton("停止演示")
        self.manual_gc_button = QPushButton("手动GC")
        button_layout.addWidget(self.start_gc_button)
        button_layout.addWidget(self.stop_gc_button)
        button_layout.addWidget(self.manual_gc_button)
        button_layout.addStretch()

        gc_layout.addLayout(button_layout)
        gc_group.setLayout(gc_layout)
        layout.addWidget(gc_group)

        # GC统计信息
        stats_group = QGroupBox("GC统计信息")
        stats_layout = QVBoxLayout()
        self.gc_stats_text = QTextEdit()
        self.gc_stats_text.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.gc_stats_text)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "垃圾回收")

        # 连接信号
        self.start_gc_button.clicked.connect(self._start_gc_demo)
        self.stop_gc_button.clicked.connect(self._stop_gc_demo)
        self.manual_gc_button.clicked.connect(self._manual_garbage_collect)
        self.set_gc_threshold_button.clicked.connect(self._set_gc_threshold)

    def _create_memory_monitor_tab(self, parent):
        """创建内存监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 内存使用图表
        chart_group = QGroupBox("内存使用监控")
        chart_layout = QVBoxLayout()
        self.memory_chart = QTextEdit()
        self.memory_chart.setFont(QFont("Courier", 9))
        self.memory_chart.setMaximumHeight(300)
        chart_layout.addWidget(self.memory_chart)
        chart_group.setLayout(chart_layout)
        layout.addWidget(chart_group)

        # 详细内存信息
        info_group = QGroupBox("详细内存信息")
        info_layout = QVBoxLayout()
        self.memory_info_table = QTableWidget()
        self.memory_info_table.setColumnCount(2)
        self.memory_info_table.setHorizontalHeaderLabels(["指标", "值"])
        info_layout.addWidget(self.memory_info_table)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        widget.setLayout(layout)
        parent.addTab(widget, "内存监控")

    def _start_memory_leak(self):
        """开始内存泄漏演示"""
        # 停止之前的Worker
        if self.current_thread and self.current_thread.isRunning():
            self.current_worker.stop_leaking()
            self.current_thread.quit()
            self.current_thread.wait()

        # 获取泄漏类型映射
        leak_type_map = {
            "列表增长泄漏": "list_growth",
            "字典增长泄漏": "dict_growth",
            "循环引用泄漏": "circular_ref",
            "无界缓存泄漏": "unbounded_cache"
        }

        leak_type = leak_type_map[self.leak_type_combo.currentText()]

        # 创建内存泄漏Worker
        self.current_worker = MemoryLeakWorker(leak_type)
        self.current_thread = QThread()

        self.current_worker.moveToThread(self.current_thread)

        # 连接信号
        self.current_worker.progress.connect(self._on_leak_progress)
        self.current_worker.memory_info.connect(self._on_leak_memory_info)
        self.current_worker.warning.connect(self._on_leak_warning)
        self.current_worker.finished.connect(self._on_leak_finished)

        self.current_thread.started.connect(self.current_worker.start_leaking)
        self.current_thread.start()

        self.status_label.setText("正在进行内存泄漏演示...")

    def _stop_memory_leak(self):
        """停止内存泄漏演示"""
        if self.current_worker and hasattr(self.current_worker, 'stop_leaking'):
            self.current_worker.stop_leaking()

    def _start_optimization_test(self):
        """开始优化测试"""
        # 停止之前的Worker
        if self.current_thread and self.current_thread.isRunning():
            self.current_worker.stop_processing()
            self.current_thread.quit()
            self.current_thread.wait()

        # 获取优化类型映射
        opt_type_map = {
            "对象池技术": "object_pool",
            "弱引用技术": "weak_refs",
            "有界缓存": "bounded_cache",
            "生成器优化": "generator"
        }

        opt_type = opt_type_map[self.opt_type_combo.currentText()]

        # 创建优化Worker
        self.current_worker = MemoryOptimizedWorker(opt_type)
        self.current_thread = QThread()

        self.current_worker.moveToThread(self.current_thread)

        # 连接信号
        self.current_worker.progress.connect(self._on_opt_progress)
        self.current_worker.memory_info.connect(self._on_opt_memory_info)
        self.current_worker.optimization_stats.connect(self._on_opt_stats)
        self.current_worker.finished.connect(self._on_opt_finished)

        self.current_thread.started.connect(self.current_worker.start_optimized_processing)
        self.current_thread.start()

        self.status_label.setText("正在进行优化测试...")

    def _stop_optimization_test(self):
        """停止优化测试"""
        if self.current_worker and hasattr(self.current_worker, 'stop_processing'):
            self.current_worker.stop_processing()

    def _start_gc_demo(self):
        """开始垃圾回收演示"""
        # 停止之前的Worker
        if self.current_thread and self.current_thread.isRunning():
            self.current_worker.stop_gc_demo()
            self.current_thread.quit()
            self.current_thread.wait()

        # 创建垃圾回收Worker
        self.current_worker = GarbageCollectorWorker()
        self.current_thread = QThread()

        self.current_worker.moveToThread(self.current_thread)

        # 连接信号
        self.current_worker.gc_stats.connect(self._on_gc_stats)
        self.current_worker.memory_info.connect(self._on_gc_memory_info)
        self.current_worker.finished.connect(self._on_gc_finished)

        self.current_thread.started.connect(self.current_worker.start_gc_demo)
        self.current_thread.start()

        self.status_label.setText("正在进行垃圾回收演示...")

    def _stop_gc_demo(self):
        """停止垃圾回收演示"""
        if self.current_worker and hasattr(self.current_worker, 'stop_gc_demo'):
            self.current_worker.stop_gc_demo()

    def _manual_garbage_collect(self):
        """手动垃圾回收"""
        collected = gc.collect()
        self._add_log(f"手动垃圾回收完成，回收了 {collected} 个对象", "gc")

    def _set_gc_threshold(self):
        """设置垃圾回收阈值"""
        threshold = self.gc_threshold_spin.value()
        gc.set_threshold(threshold, threshold * 1.1, threshold * 1.2)
        self._add_log(f"垃圾回收阈值已设置为: {threshold}", "gc")

    def _on_leak_progress(self, progress: int):
        """泄漏进度更新"""
        # 更新进度显示
        pass

    def _on_leak_memory_info(self, memory_info: dict):
        """泄漏内存信息更新"""
        self._update_leak_stats(memory_info)

    def _on_leak_warning(self, warning: str):
        """内存警告"""
        self.leak_warning_log.append(f"[警告] {warning}")

    def _on_leak_finished(self):
        """泄漏演示完成"""
        self.status_label.setText("内存泄漏演示完成")

    def _on_opt_progress(self, progress: int):
        """优化测试进度更新"""
        pass

    def _on_opt_memory_info(self, memory_info: dict):
        """优化测试内存信息更新"""
        self._update_opt_stats(memory_info)

    def _on_opt_stats(self, stats: dict):
        """优化统计信息更新"""
        self._update_optimization_stats(stats)

    def _on_opt_finished(self):
        """优化测试完成"""
        self.status_label.setText("优化测试完成")

    def _on_gc_stats(self, stats: dict):
        """垃圾回收统计更新"""
        gc_text = "垃圾回收统计信息\n"
        gc_text += "=" * 30 + "\n"
        gc_text += f"当前对象数量: {stats['object_count']:,}\n"
        gc_text += f"初始对象数量: {stats['initial_objects']:,}\n"
        gc_text += f"对象增长: {stats['object_count'] - stats['initial_objects']:,}\n"
        gc_text += f"内存增长: {stats['memory_increase']:.1f} MB\n"

        # 添加详细的GC统计
        for i, collection_stats in enumerate(stats['collections']):
            gc_text += f"\n回收代数 {i}:\n"
            gc_text += f"  回收次数: {collection_stats.get('collections', 0)}\n"
            gc_text += f"  回收对象: {collection_stats.get('collected', 0):,}\n"
            gc_text += f"  回收不可达: {collection_stats.get('uncollectable', 0):,}\n"

        self.gc_stats_text.setText(gc_text)

    def _on_gc_memory_info(self, memory_info: dict):
        """垃圾回收内存信息更新"""
        self._update_memory_info_table(memory_info)

    def _on_gc_finished(self):
        """垃圾回收演示完成"""
        self.status_label.setText("垃圾回收演示完成")

    def _update_leak_stats(self, memory_info: dict):
        """更新泄漏统计"""
        if self.current_worker and hasattr(self.current_worker, 'get_memory_stats'):
            leak_stats = self.current_worker.get_memory_stats()

            self.leak_stats_table.setRowCount(len(leak_stats))
            for row, (key, value) in enumerate(leak_stats.items()):
                self.leak_stats_table.setItem(row, 0, QTableWidgetItem(key))
                self.leak_stats_table.setItem(row, 1, QTableWidgetItem(str(value)))

    def _update_opt_stats(self, memory_info: dict):
        """更新优化统计"""
        # 更新内存信息
        self._update_memory_info_table(memory_info)

    def _update_optimization_stats(self, stats: dict):
        """更新优化统计"""
        self.opt_stats_table.setRowCount(len(stats))
        for row, (key, value) in enumerate(stats.items()):
            display_value = f"{value:.2%}" if isinstance(value, float) and key == 'reuse_rate' else str(value)
            self.opt_stats_table.setItem(row, 0, QTableWidgetItem(key))
            self.opt_stats_table.setItem(row, 1, QTableWidgetItem(display_value))

    def _update_memory_info_table(self, memory_info: dict):
        """更新内存信息表格"""
        self.memory_info_table.setRowCount(len(memory_info))
        for row, (key, value) in enumerate(memory_info.items()):
            display_key = {
                'rss': '物理内存(MB)',
                'vms': '虚拟内存(MB)',
                'percent': '内存使用率(%)',
                'increase': '内存增长(MB)'
            }.get(key, key)

            display_value = f"{value:.1f}" if isinstance(value, float) else str(value)
            if key == 'percent':
                display_value = f"{value:.1f}%"

            self.memory_info_table.setItem(row, 0, QTableWidgetItem(display_key))
            self.memory_info_table.setItem(row, 1, QTableWidgetItem(display_value))

    def _update_memory_display(self):
        """更新内存显示"""
        memory_info = self.memory_monitor.get_memory_info()

        # 更新进度条
        self.memory_progress.setValue(int(memory_info['rss']))
        self.memory_label.setText(f"{memory_info['rss']:.1f} MB")

        # 更新内存图表
        self._update_memory_chart(memory_info)

    def _update_memory_chart(self, memory_info: dict):
        """更新内存图表"""
        chart_text = f"内存使用实时监控 - {time.strftime('%H:%M:%S')}\n"
        chart_text += "=" * 50 + "\n"
        chart_text += f"物理内存: {memory_info['rss']:.1f} MB\n"
        chart_text += f"虚拟内存: {memory_info['vms']:.1f} MB\n"
        chart_text += f"使用率: {memory_info['percent']:.1f}%\n"
        chart_text += f"相对增长: {memory_info['increase']:.1f} MB\n"

        # 添加简单的ASCII图表
        if memory_info['rss'] > 0:
            bar_length = min(50, int(memory_info['rss'] / 10))  # 每10MB一个字符
            chart_text += f"\n使用情况: [{'█' * bar_length}{' ' * (50 - bar_length)}] {memory_info['rss']:.1f}MB\n"

        self.memory_chart.setText(chart_text)

    def _add_log(self, message: str, log_type: str = "general"):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"

        if log_type == "gc":
            self.gc_stats_text.append(log_message)
            scrollbar = self.gc_stats_text.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭时的清理"""
        # 停止所有Worker
        if self.current_worker:
            if hasattr(self.current_worker, 'stop_leaking'):
                self.current_worker.stop_leaking()
            if hasattr(self.current_worker, 'stop_processing'):
                self.current_worker.stop_processing()
            if hasattr(self.current_worker, 'stop_gc_demo'):
                self.current_worker.stop_gc_demo()

        if self.current_thread and self.current_thread.isRunning():
            self.current_thread.quit()
            self.current_thread.wait()

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = MemoryOptimizationWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()