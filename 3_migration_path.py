#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第零章示例 4：从 threading 到 QThread 的迁移路径
平滑过渡策略和渐进式学习方法

这个示例展示了从 Python threading 平滑迁移到 PyQt QThread 的三种方法：
1. 阶段1：threading + 安全GUI更新机制
2. 阶段2：混合模式（threading + PyQt信号）
3. 阶段3：纯QThread实现

运行这个示例：
python 3_migration_path.py
"""

import sys
import time
import threading
import queue
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QTextEdit, QProgressBar,
                            QTabWidget, QGroupBox, QMessageBox)
from PyQt5.QtCore import QThread, pyqtSignal, QObject, QTimer, Qt

class MigrationPathDemo:
    """迁移路径演示类"""

    def __init__(self):
        print("🎓 第零章示例 4：threading 到 QThread 迁移路径")
        print("=" * 60)
        print("平滑过渡策略和渐进式学习方法")
        print("=" * 60)

    def demonstrate_migration_philosophy(self):
        """演示迁移理念"""
        print("\n🎯 迁移理念")
        print("-" * 40)

        print("💡 核心原则：")
        print("1. 不要一次性重写所有代码")
        print("2. 保持现有功能正常工作")
        print("3. 逐步引入 Qt 概念")
        print("4. 重点关注线程安全问题")
        print()

        print("📈 三阶段迁移策略：")
        print()
        print("阶段 1: 基础安全化")
        print("┌─────────────────────────────────┐")
        print("│ threading.Thread                │")
        print("│ +                              │")
        print("│ QTimer 主线程更新              │")
        print("│ +                              │")
        print("│ queue.Queue 通信               │")
        print("└─────────────────────────────────┘")
        print("目标：解决线程安全问题")
        print()

        print("阶段 2: 混合模式")
        print("┌─────────────────────────────────┐")
        print("│ threading.Thread                │")
        print("│ ↓                              │")
        print("│ PyQt 信号槽机制                 │")
        print("│ ↓                              │")
        print("│ 逐步理解 Qt 概念               │")
        print("└─────────────────────────────────┘")
        print("目标：熟悉 Qt 信号槽机制")
        print()

        print("阶段 3: 完全迁移")
        print("┌─────────────────────────────────┐")
        print("│ QThread                         │")
        print("│ +                              │")
        print("│ 纯信号槽通信                   │")
        print("│ +                              │")
        print("│ Qt 框架完全集成                │")
        print("└─────────────────────────────────┘")
        print("目标：充分利用 Qt 框架优势")

class Stage1SafeThreading(QObject):
    """阶段1：安全的 threading 实现"""

    # 定义信号用于安全通信
    log_message = pyqtSignal(str)
    progress_update = pyqtSignal(int)
    task_finished = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.result_queue = queue.Queue()
        self.worker_thread = None
        self.is_running = False

    def start_safe_task(self, task_name, duration):
        """启动安全的任务"""
        if self.worker_thread and self.worker_thread.is_alive():
            self.log_message.emit(f"任务 {task_name} 已在运行中")
            return

        self.is_running = True
        self.log_message.emit(f"启动阶段1安全任务: {task_name}")

        # 工作函数
        def worker_function():
            try:
                for i in range(0, 101, 10):
                    if not self.is_running:
                        break

                    # 模拟工作
                    time.sleep(duration * 0.1)

                    # 将结果放入队列（线程安全）
                    self.result_queue.put(('progress', i, f"处理中 {i}%"))

                if self.is_running:
                    result = f"{task_name} 完成"
                    self.result_queue.put(('finished', 100, result))
            except Exception as e:
                self.result_queue.put(('error', 0, f"错误: {e}"))

        # 启动工作线程
        self.worker_thread = threading.Thread(
            target=worker_function,
            name=f"Stage1Worker-{task_name}"
        )
        self.worker_thread.start()

        # 设置定时器检查队列
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self.check_result_queue)
        self.check_timer.start(100)  # 每100ms检查一次

    def check_result_queue(self):
        """检查结果队列并安全更新GUI"""
        try:
            while not self.result_queue.empty():
                msg_type, progress, message = self.result_queue.get_nowait()

                if msg_type == 'progress':
                    self.progress_update.emit(progress)
                    self.log_message.emit(message)
                elif msg_type == 'finished':
                    self.progress_update.emit(progress)
                    self.log_message.emit(message)
                    self.task_finished.emit(message)
                    self.stop_task()
                elif msg_type == 'error':
                    self.log_message.emit(message)
                    self.stop_task()
        except queue.Empty:
            pass

    def stop_task(self):
        """停止任务"""
        self.is_running = False
        if hasattr(self, 'check_timer'):
            self.check_timer.stop()

        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=1)

class Stage2HybridMode(QObject):
    """阶段2：混合模式（threading + PyQt信号）"""

    # 定义信号
    task_started = pyqtSignal(str)
    task_progress = pyqtSignal(int, str)
    task_completed = pyqtSignal(str)
    task_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.worker_thread = None

    def start_hybrid_task(self, task_name, duration):
        """启动混合模式任务"""
        if self.worker_thread and self.worker_thread.is_alive():
            self.task_error.emit(f"任务 {task_name} 已在运行中")
            return

        self.task_started.emit(f"启动阶段2混合任务: {task_name}")

        # 工作函数
        def worker_function():
            try:
                # 在工作线程中可以直接发射信号
                for i in range(0, 101, 15):
                    # 模拟工作
                    time.sleep(duration * 0.15)

                    # 直接发射信号（Qt会处理线程安全）
                    self.task_progress.emit(i, f"混合模式处理中 {i}%")

                result = f"{task_name} 完成"
                self.task_completed.emit(result)

            except Exception as e:
                self.task_error.emit(f"混合模式错误: {e}")

        # 启动工作线程
        self.worker_thread = threading.Thread(
            target=worker_function,
            name=f"Stage2Worker-{task_name}"
        )
        self.worker_thread.start()

    def stop_task(self):
        """停止任务"""
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=1)

class Stage3PureQThread(QThread):
    """阶段3：纯 QThread 实现"""

    # 定义信号
    task_started = pyqtSignal(str)
    task_progress = pyqtSignal(int, str)
    task_completed = pyqtSignal(str)
    task_error = pyqtSignal(str)

    def __init__(self, task_name, duration):
        super().__init__()
        self.task_name = task_name
        self.duration = duration
        self.setObjectName(f"Stage3Worker-{task_name}")

    def run(self):
        """重写 run 方法"""
        try:
            self.task_started.emit(f"启动阶段3 QThread 任务: {self.task_name}")

            for i in range(0, 101, 20):
                if self.isInterruptionRequested():
                    self.task_error.emit("任务被中断")
                    return

                # 模拟工作
                time.sleep(self.duration * 0.2)

                self.task_progress.emit(i, f"QThread 处理中 {i}%")

            result = f"{self.task_name} 完成"
            self.task_completed.emit(result)

        except Exception as e:
            self.task_error.emit(f"QThread 错误: {e}")

class MigrationComparisonWindow(QWidget):
    """迁移对比演示窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("threading 到 QThread 迁移路径演示")
        self.setGeometry(100, 100, 900, 700)

        self.init_ui()
        self.setup_workers()

    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()

        # 标题
        title = QLabel("threading → QThread 迁移路径演示")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # 创建选项卡
        self.tab_widget = QTabWidget()

        # 阶段1选项卡
        self.stage1_tab = QWidget()
        self.setup_stage1_tab()
        self.tab_widget.addTab(self.stage1_tab, "阶段1: 安全threading")

        # 阶段2选项卡
        self.stage2_tab = QWidget()
        self.setup_stage2_tab()
        self.tab_widget.addTab(self.stage2_tab, "阶段2: 混合模式")

        # 阶段3选项卡
        self.stage3_tab = QWidget()
        self.setup_stage3_tab()
        self.tab_widget.addTab(self.stage3_tab, "阶段3: 纯QThread")

        # 对比选项卡
        self.comparison_tab = QWidget()
        self.setup_comparison_tab()
        self.tab_widget.addTab(self.comparison_tab, "三阶段对比")

        layout.addWidget(self.tab_widget)

        # 控制按钮
        control_layout = QHBoxLayout()
        self.clear_all_btn = QPushButton("清空所有日志")
        self.clear_all_btn.clicked.connect(self.clear_all_logs)

        self.about_btn = QPushButton("关于迁移策略")
        self.about_btn.clicked.connect(self.show_migration_info)

        control_layout.addWidget(self.clear_all_btn)
        control_layout.addWidget(self.about_btn)
        layout.addLayout(control_layout)

        self.setLayout(layout)

    def setup_stage1_tab(self):
        """设置阶段1选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("阶段1：使用 threading + QTimer + Queue 实现线程安全")
        info.setStyleSheet("background-color: #e8f4fd; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 控制区域
        control_group = QGroupBox("任务控制")
        control_layout = QVBoxLayout()

        self.stage1_btn = QPushButton("启动阶段1任务")
        self.stage1_btn.clicked.connect(self.start_stage1_task)
        self.stage1_stop_btn = QPushButton("停止任务")
        self.stage1_stop_btn.clicked.connect(self.stop_stage1_task)
        self.stage1_stop_btn.setEnabled(False)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.stage1_btn)
        button_layout.addWidget(self.stage1_stop_btn)
        control_layout.addLayout(button_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 状态显示
        status_group = QGroupBox("状态信息")
        status_layout = QVBoxLayout()

        self.stage1_status = QLabel("状态: 等待")
        self.stage1_progress = QProgressBar()

        status_layout.addWidget(self.stage1_status)
        status_layout.addWidget(self.stage1_progress)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        # 日志显示
        log_group = QGroupBox("执行日志")
        log_layout = QVBoxLayout()

        self.stage1_log = QTextEdit()
        self.stage1_log.setPlaceholderText("阶段1执行日志...")
        self.stage1_log.setMaximumHeight(300)

        log_layout.addWidget(self.stage1_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        self.stage1_tab.setLayout(layout)

    def setup_stage2_tab(self):
        """设置阶段2选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("阶段2：混合模式 - threading + PyQt 信号槽")
        info.setStyleSheet("background-color: #fff4e6; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 控制区域
        control_group = QGroupBox("任务控制")
        control_layout = QVBoxLayout()

        self.stage2_btn = QPushButton("启动阶段2任务")
        self.stage2_btn.clicked.connect(self.start_stage2_task)
        self.stage2_stop_btn = QPushButton("停止任务")
        self.stage2_stop_btn.clicked.connect(self.stop_stage2_task)
        self.stage2_stop_btn.setEnabled(False)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.stage2_btn)
        button_layout.addWidget(self.stage2_stop_btn)
        control_layout.addLayout(button_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 状态显示
        status_group = QGroupBox("状态信息")
        status_layout = QVBoxLayout()

        self.stage2_status = QLabel("状态: 等待")
        self.stage2_progress = QProgressBar()

        status_layout.addWidget(self.stage2_status)
        status_layout.addWidget(self.stage2_progress)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        # 日志显示
        log_group = QGroupBox("执行日志")
        log_layout = QVBoxLayout()

        self.stage2_log = QTextEdit()
        self.stage2_log.setPlaceholderText("阶段2执行日志...")
        self.stage2_log.setMaximumHeight(300)

        log_layout.addWidget(self.stage2_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        self.stage2_tab.setLayout(layout)

    def setup_stage3_tab(self):
        """设置阶段3选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("阶段3：纯 QThread 实现，充分利用 Qt 框架优势")
        info.setStyleSheet("background-color: #e8f5e8; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 控制区域
        control_group = QGroupBox("任务控制")
        control_layout = QVBoxLayout()

        self.stage3_btn = QPushButton("启动阶段3任务")
        self.stage3_btn.clicked.connect(self.start_stage3_task)
        self.stage3_stop_btn = QPushButton("停止任务")
        self.stage3_stop_btn.clicked.connect(self.stop_stage3_task)
        self.stage3_stop_btn.setEnabled(False)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.stage3_btn)
        button_layout.addWidget(self.stage3_stop_btn)
        control_layout.addLayout(button_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 状态显示
        status_group = QGroupBox("状态信息")
        status_layout = QVBoxLayout()

        self.stage3_status = QLabel("状态: 等待")
        self.stage3_progress = QProgressBar()

        status_layout.addWidget(self.stage3_status)
        status_layout.addWidget(self.stage3_progress)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        # 日志显示
        log_group = QGroupBox("执行日志")
        log_layout = QVBoxLayout()

        self.stage3_log = QTextEdit()
        self.stage3_log.setPlaceholderText("阶段3执行日志...")
        self.stage3_log.setMaximumHeight(300)

        log_layout.addWidget(self.stage3_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        self.stage3_tab.setLayout(layout)

    def setup_comparison_tab(self):
        """设置对比选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("三阶段对比：同时运行三个阶段的任务，观察差异")
        info.setStyleSheet("background-color: #f0f0f0; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 控制区域
        control_group = QGroupBox("对比控制")
        control_layout = QHBoxLayout()

        self.compare_all_btn = QPushButton("同时启动三个阶段")
        self.compare_all_btn.clicked.connect(self.start_comparison)
        self.stop_all_btn = QPushButton("停止所有任务")
        self.stop_all_btn.clicked.connect(self.stop_all_tasks)
        self.stop_all_btn.setEnabled(False)

        control_layout.addWidget(self.compare_all_btn)
        control_layout.addWidget(self.stop_all_btn)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 对比结果
        result_group = QGroupBox("对比结果")
        result_layout = QVBoxLayout()

        self.comparison_result = QLabel("等待对比测试...")
        self.comparison_result.setStyleSheet("font-size: 14px; padding: 10px;")
        result_layout.addWidget(self.comparison_result)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        # 详细日志
        log_group = QGroupBox("详细日志")
        log_layout = QVBoxLayout()

        self.comparison_log = QTextEdit()
        self.comparison_log.setPlaceholderText("对比测试日志...")
        self.comparison_log.setMaximumHeight(250)

        log_layout.addWidget(self.comparison_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        self.comparison_tab.setLayout(layout)

    def setup_workers(self):
        """设置工作者"""
        # 阶段1工作者
        self.stage1_worker = Stage1SafeThreading()
        self.stage1_worker.log_message.connect(lambda msg: self.add_log(self.stage1_log, msg))
        self.stage1_worker.progress_update.connect(self.stage1_progress.setValue)
        self.stage1_worker.progress_update.connect(lambda v: self.stage1_status.setText(f"状态: 进度 {v}%"))
        self.stage1_worker.task_finished.connect(lambda msg: self.add_log(self.stage1_log, f"✅ {msg}"))

        # 阶段2工作者
        self.stage2_worker = Stage2HybridMode()
        self.stage2_worker.task_started.connect(lambda msg: self.add_log(self.stage2_log, msg))
        self.stage2_worker.task_progress.connect(lambda p, msg: self.stage2_progress.setValue(p))
        self.stage2_worker.task_progress.connect(lambda p, msg: self.stage2_status.setText(f"状态: {msg}"))
        self.stage2_worker.task_completed.connect(lambda msg: self.add_log(self.stage2_log, f"✅ {msg}"))
        self.stage2_worker.task_error.connect(lambda msg: self.add_log(self.stage2_log, f"❌ {msg}"))

        # 阶段3工作者
        self.stage3_worker = None  # 按需创建

    def add_log(self, text_edit, message):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        text_edit.append(f"[{timestamp}] {message}")

    def start_stage1_task(self):
        """启动阶段1任务"""
        self.stage1_btn.setEnabled(False)
        self.stage1_stop_btn.setEnabled(True)
        self.stage1_log.clear()
        self.stage1_progress.setValue(0)

        self.add_log(self.stage1_log, "=== 启动阶段1任务 ===")
        self.stage1_worker.start_safe_task("阶段1测试任务", 5)

    def stop_stage1_task(self):
        """停止阶段1任务"""
        self.stage1_worker.stop_task()
        self.stage1_btn.setEnabled(True)
        self.stage1_stop_btn.setEnabled(False)
        self.add_log(self.stage1_log, "=== 任务已停止 ===")

    def start_stage2_task(self):
        """启动阶段2任务"""
        self.stage2_btn.setEnabled(False)
        self.stage2_stop_btn.setEnabled(True)
        self.stage2_log.clear()
        self.stage2_progress.setValue(0)

        self.add_log(self.stage2_log, "=== 启动阶段2任务 ===")
        self.stage2_worker.start_hybrid_task("阶段2测试任务", 5)

    def stop_stage2_task(self):
        """停止阶段2任务"""
        self.stage2_worker.stop_task()
        self.stage2_btn.setEnabled(True)
        self.stage2_stop_btn.setEnabled(False)
        self.add_log(self.stage2_log, "=== 任务已停止 ===")

    def start_stage3_task(self):
        """启动阶段3任务"""
        if self.stage3_worker and self.stage3_worker.isRunning():
            self.add_log(self.stage3_log, "任务已在运行中")
            return

        self.stage3_btn.setEnabled(False)
        self.stage3_stop_btn.setEnabled(True)
        self.stage3_log.clear()
        self.stage3_progress.setValue(0)

        self.add_log(self.stage3_log, "=== 启动阶段3任务 ===")

        self.stage3_worker = Stage3PureQThread("阶段3测试任务", 5)
        self.stage3_worker.task_started.connect(lambda msg: self.add_log(self.stage3_log, msg))
        self.stage3_worker.task_progress.connect(lambda p, msg: self.stage3_progress.setValue(p))
        self.stage3_worker.task_progress.connect(lambda p, msg: self.stage3_status.setText(f"状态: {msg}"))
        self.stage3_worker.task_completed.connect(lambda msg: self.add_log(self.stage3_log, f"✅ {msg}"))
        self.stage3_worker.task_error.connect(lambda msg: self.add_log(self.stage3_log, f"❌ {msg}"))
        self.stage3_worker.finished.connect(self.on_stage3_finished)

        self.stage3_worker.start()

    def stop_stage3_task(self):
        """停止阶段3任务"""
        if self.stage3_worker:
            self.stage3_worker.requestInterruption()
        self.stage3_btn.setEnabled(True)
        self.stage3_stop_btn.setEnabled(False)
        self.add_log(self.stage3_log, "=== 任务停止请求已发送 ===")

    def on_stage3_finished(self):
        """阶段3任务完成处理"""
        self.stage3_btn.setEnabled(True)
        self.stage3_stop_btn.setEnabled(False)

    def start_comparison(self):
        """启动对比测试"""
        self.compare_all_btn.setEnabled(False)
        self.stop_all_btn.setEnabled(True)
        self.comparison_log.clear()

        self.add_log(self.comparison_log, "=== 开始三阶段对比测试 ===")
        self.comparison_result.setText("测试进行中...")

        start_time = time.time()
        self.comparison_start_time = start_time

        # 同时启动三个阶段
        self.stage1_btn.setEnabled(False)
        self.stage2_btn.setEnabled(False)
        self.stage3_btn.setEnabled(False)

        # 记录开始时间
        self.stage_times = {}

        # 启动阶段1
        self.add_log(self.comparison_log, "启动阶段1...")
        self.stage1_worker.start_safe_task("对比测试-阶段1", 3)
        self.stage_times['stage1'] = time.time()

        # 启动阶段2
        QTimer.singleShot(500, lambda: self.add_log(self.comparison_log, "启动阶段2..."))
        QTimer.singleShot(500, lambda: self.stage2_worker.start_hybrid_task("对比测试-阶段2", 3))
        QTimer.singleShot(500, lambda: self.stage_times.__setitem__('stage2', time.time()))

        # 启动阶段3
        QTimer.singleShot(1000, lambda: self.add_log(self.comparison_log, "启动阶段3..."))
        QTimer.singleShot(1000, self.start_stage3_comparison)

        # 设置完成检查定时器
        self.completion_check_timer = QTimer()
        self.completion_check_timer.timeout.connect(self.check_comparison_completion)
        self.completion_check_timer.start(500)

    def start_stage3_comparison(self):
        """启动阶段3对比任务"""
        self.stage3_worker = Stage3PureQThread("对比测试-阶段3", 3)
        self.stage3_worker.task_started.connect(lambda msg: self.add_log(self.comparison_log, msg))
        self.stage3_worker.task_progress.connect(lambda p, msg: self.add_log(self.comparison_log, f"阶段3进度: {msg}"))
        self.stage3_worker.task_completed.connect(self.on_stage3_comparison_completed)
        self.stage3_worker.task_error.connect(lambda msg: self.add_log(self.comparison_log, f"阶段3错误: {msg}"))
        self.stage3_worker.finished.connect(self.on_stage3_finished)

        self.stage3_worker.start()
        self.stage_times['stage3'] = time.time()

    def on_stage3_comparison_completed(self, msg):
        """阶段3对比任务完成"""
        self.add_log(self.comparison_log, f"✅ 阶段3完成: {msg}")

    def check_comparison_completion(self):
        """检查对比测试完成状态"""
        # 简单的完成检查（实际应该更精确）
        if self.stage1_worker.result_queue.empty() and not self.stage2_worker.worker_thread and (not self.stage3_worker or not self.stage3_worker.isRunning()):
            self.completion_check_timer.stop()
            self.complete_comparison()

    def complete_comparison(self):
        """完成对比测试"""
        end_time = time.time()
        total_time = end_time - self.comparison_start_time

        self.add_log(self.comparison_log, f"=== 对比测试完成 ===")
        self.add_log(self.comparison_log, f"总耗时: {total_time:.2f} 秒")

        # 显示对比结果
        result_text = f"""
🎯 对比测试结果：

总执行时间: {total_time:.2f} 秒

📊 各阶段特点：
• 阶段1 (安全threading): 使用 Queue + QTimer，最复杂但可控
• 阶段2 (混合模式): threading + PyQt信号，过渡方案
• 阶段3 (纯QThread): 最简洁，充分利用Qt框架

💡 迁移建议：
- 新项目：直接使用阶段3
- 现有项目：从阶段1开始逐步迁移
- 复杂场景：根据实际需求选择合适方案
        """

        self.comparison_result.setText(result_text)
        self.compare_all_btn.setEnabled(True)
        self.stop_all_btn.setEnabled(False)

        # 恢复按钮状态
        self.stage1_btn.setEnabled(True)
        self.stage2_btn.setEnabled(True)
        self.stage3_btn.setEnabled(True)

    def stop_all_tasks(self):
        """停止所有任务"""
        self.add_log(self.comparison_log, "=== 停止所有任务 ===")

        self.stop_stage1_task()
        self.stop_stage2_task()
        self.stop_stage3_task()

        if hasattr(self, 'completion_check_timer'):
            self.completion_check_timer.stop()

        self.compare_all_btn.setEnabled(True)
        self.stop_all_btn.setEnabled(False)

    def clear_all_logs(self):
        """清空所有日志"""
        self.stage1_log.clear()
        self.stage2_log.clear()
        self.stage3_log.clear()
        self.comparison_log.clear()

        # 重置状态
        self.stage1_status.setText("状态: 等待")
        self.stage2_status.setText("状态: 等待")
        self.stage3_status.setText("状态: 等待")

        self.stage1_progress.setValue(0)
        self.stage2_progress.setValue(0)
        self.stage3_progress.setValue(0)

        self.comparison_result.setText("等待对比测试...")

    def show_migration_info(self):
        """显示迁移信息"""
        info_text = """
🎓 threading 到 QThread 迁移策略

📋 迁移原则：
1. 保持功能稳定
2. 逐步引入Qt概念
3. 重点关注线程安全
4. 充分测试每个阶段

🎯 适用场景：
• 阶段1: 现有项目需要快速修复线程安全问题
• 阶段2: 学习Qt信号槽机制的过渡阶段
• 阶段3: 新项目或完全重构的项目

💡 最佳实践：
- 优先选择阶段3（纯QThread）
- 如果必须迁移，按阶段顺序进行
- 每个阶段都要充分测试
- 注意性能和资源使用差异
        """

        QMessageBox.information(self, "迁移策略说明", info_text)

def main():
    """主函数"""
    print("🚀 启动 threading 到 QThread 迁移路径演示程序")
    print("这个程序展示了从 Python threading 平滑迁移到 PyQt QThread 的方法")
    print()

    # 创建演示实例
    demo = MigrationPathDemo()
    demo.demonstrate_migration_philosophy()

    # 创建 QApplication
    app = QApplication(sys.argv)

    try:
        # 创建并显示窗口
        window = MigrationComparisonWindow()
        window.show()

        print("\n🖥️ GUI 演示窗口已启动！")
        print("请在窗口中体验三个迁移阶段的差异")
        print("建议按顺序体验：阶段1 → 阶段2 → 阶段3 → 对比测试")

        return app.exec_()

    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())