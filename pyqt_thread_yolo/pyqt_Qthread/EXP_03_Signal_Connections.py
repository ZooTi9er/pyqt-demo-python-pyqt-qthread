#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_03_Signal_Connections.py - 信号槽连接模式演示

本实验演示PyQt多线程中信号槽的不同连接模式：
1. 标准连接模式 - 最常用的连接方式
2. 高级连接模式 - 包含更多控制和监控
3. 队列连接模式 - 确保在主线程执行
4. 连接类型对比和性能分析
5. 信号追踪和调试工具

对应文档：pyqt_qthread_class.md 第四部分：信号槽连接模式 (line 747-799)
"""

import sys
import time
import threading
from collections import defaultdict
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QComboBox, QCheckBox,
                            QSpinBox, QTabWidget)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt
from PyQt5.QtGui import QFont

class SignalTracker(QObject):
    """
    信号追踪器 - 用于调试信号槽连接
    """
    def __init__(self):
        super().__init__()
        self.signal_counts = defaultdict(int)
        self.signal_times = defaultdict(list)

    def track_signal(self, signal_name):
        """追踪信号发射"""
        self.signal_counts[signal_name] += 1
        current_time = time.time()
        self.signal_times[signal_name].append(current_time)

        count = self.signal_counts[signal_name]
        elapsed = current_time - self.signal_times[signal_name][0] if self.signal_times[signal_name] else 0
        return f"[Signal] {signal_name} 发射 (第{count}次, 累计{elapsed:.3f}秒)"

    def track_slot(self, slot_name):
        """追踪槽函数调用"""
        return f"[Slot] {slot_name} 被调用"

    def get_statistics(self):
        """获取信号统计信息"""
        stats = {}
        for signal_name, count in self.signal_counts.items():
            times = self.signal_times[signal_name]
            if len(times) > 1:
                total_time = times[-1] - times[0]
                frequency = count / total_time if total_time > 0 else 0
            else:
                total_time = 0
                frequency = 0

            stats[signal_name] = {
                'count': count,
                'total_time': total_time,
                'frequency': frequency
            }
        return stats

class ConnectionTestWorker(QObject):
    """
    连接测试Worker - 演示不同信号槽连接模式
    """
    # 基础信号
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    # 测试信号
    test_signal = pyqtSignal(str, int)
    batch_signal = pyqtSignal(list)
    high_frequency_signal = pyqtSignal(int)

    def __init__(self, config):
        super().__init__()
        self.config = config
        self._is_running = True
        self.tracker = SignalTracker()

    @pyqtSlot()
    def execute(self):
        """执行测试任务"""
        try:
            # 基础进度测试
            self._test_basic_progress()

            # 高频信号测试
            if self.config.get('test_high_frequency', False):
                self._test_high_frequency_signals()

            # 批量信号测试
            if self.config.get('test_batch_signals', False):
                self._test_batch_signals()

            if self._is_running:
                self.finished.emit()

        except Exception as e:
            self.error.emit(f"测试执行失败: {str(e)}")

    def _test_basic_progress(self):
        """基础进度信号测试"""
        total = self.config.get('progress_steps', 50)
        delay = self.config.get('step_delay', 0.05)

        for i in range(1, total + 1):
            if not self._is_running:
                break

            time.sleep(delay)
            progress = int((i / total) * 100)

            # 追踪信号
            track_msg = self.tracker.track_signal(f"progress({progress})")

            # 发射信号
            self.progress.emit(progress)
            self.test_signal.emit(f"步骤{i}", progress)

    def _test_high_frequency_signals(self):
        """高频信号测试"""
        count = self.config.get('high_freq_count', 1000)
        delay = self.config.get('high_freq_delay', 0.001)

        for i in range(count):
            if not self._is_running:
                break

            time.sleep(delay)
            track_msg = self.tracker.track_signal(f"high_freq({i})")
            self.high_frequency_signal.emit(i)

    def _test_batch_signals(self):
        """批量信号测试"""
        batch_size = self.config.get('batch_size', 10)
        total_items = self.config.get('batch_total', 50)

        for i in range(0, total_items, batch_size):
            if not self._is_running:
                break

            batch = list(range(i, min(i + batch_size, total_items)))
            track_msg = self.tracker.track_signal(f"batch({len(batch)})")
            self.batch_signal.emit(batch)

            time.sleep(0.1)

    def stop(self):
        """停止测试"""
        self._is_running = False

class SignalPatterns:
    """
    信号槽连接的最佳实践模式
    """

    @staticmethod
    def standard_connections(thread, worker, controller):
        """
        标准连接模式 - 最常用
        """
        # 线程生命周期管理
        thread.started.connect(worker.execute)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)

        # 任务通信
        worker.progress.connect(controller.update_progress)
        worker.finished.connect(controller.task_completed)
        worker.error.connect(controller.handle_error)

        return "标准连接模式建立完成"

    @staticmethod
    def advanced_connections(thread, worker, controller):
        """
        高级连接模式 - 包含更多控制
        """
        # 基础连接
        msg = SignalPatterns.standard_connections(thread, worker, controller)

        # 状态监控
        thread.started.connect(controller.on_thread_started)
        thread.finished.connect(controller.on_thread_finished)

        # 错误处理增强
        worker.error.connect(controller.log_error)
        worker.error.connect(controller.cleanup_on_error)

        return msg + "\n高级连接模式建立完成"

    @staticmethod
    def queued_connections(worker, controller):
        """
        队列连接模式 - 确保在主线程执行
        """
        # 显式使用队列连接（默认的跨线程连接方式）
        worker.progress.connect(
            controller.update_progress,
            type=Qt.QueuedConnection
        )
        worker.finished.connect(
            controller.task_completed,
            type=Qt.QueuedConnection
        )

        return "队列连接模式建立完成"

class ConnectionTestWindow(QMainWindow):
    """
    信号槽连接测试窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_03: 信号槽连接模式演示")
        self.setGeometry(100, 100, 1000, 800)

        # 线程和Worker引用
        self.thread = None
        self.worker = None

        # 统计数据
        self.signal_stats = {}
        self.start_time = None

        # 初始化UI
        self._setup_ui()

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("PyQt 信号槽连接模式演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：连接模式测试
        self._create_connection_test_tab(tab_widget)

        # 选项卡2：信号追踪器
        self._create_signal_tracker_tab(tab_widget)

        # 选项卡3：性能分析
        self._create_performance_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.start_button = QPushButton("开始测试")
        self.stop_button = QPushButton("停止测试")
        self.clear_button = QPushButton("清空日志")

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.clear_button)
        main_layout.addLayout(button_layout)

        # 状态显示
        status_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.status_label = QLabel("准备就绪")
        status_layout.addWidget(QLabel("测试进度:"))
        status_layout.addWidget(self.progress_bar)
        status_layout.addWidget(self.status_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

        # 连接信号
        self.start_button.clicked.connect(self.start_test)
        self.stop_button.clicked.connect(self.stop_test)
        self.clear_button.clicked.connect(self.clear_logs)

        # 初始状态
        self.stop_button.setEnabled(False)

    def _create_connection_test_tab(self, parent):
        """创建连接测试选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 连接模式选择
        mode_group = QGroupBox("连接模式选择")
        mode_layout = QVBoxLayout()

        self.connection_mode_combo = QComboBox()
        self.connection_mode_combo.addItems([
            "标准连接模式",
            "高级连接模式",
            "队列连接模式"
        ])
        mode_layout.addWidget(QLabel("选择连接模式:"))
        mode_layout.addWidget(self.connection_mode_combo)
        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)

        # 测试配置
        config_group = QGroupBox("测试配置")
        config_layout = QVBoxLayout()

        # 基础配置
        basic_layout = QHBoxLayout()
        basic_layout.addWidget(QLabel("进度步骤:"))
        self.progress_steps_spin = QSpinBox()
        self.progress_steps_spin.setRange(10, 200)
        self.progress_steps_spin.setValue(50)
        basic_layout.addWidget(self.progress_steps_spin)

        basic_layout.addWidget(QLabel("步骤延迟(ms):"))
        self.step_delay_spin = QSpinBox()
        self.step_delay_spin.setRange(10, 1000)
        self.step_delay_spin.setValue(50)
        basic_layout.addWidget(self.step_delay_spin)
        basic_layout.addStretch()

        config_layout.addLayout(basic_layout)

        # 高级测试选项
        self.high_freq_checkbox = QCheckBox("启用高频信号测试")
        self.batch_signals_checkbox = QCheckBox("启用批量信号测试")
        config_layout.addWidget(self.high_freq_checkbox)
        config_layout.addWidget(self.batch_signals_checkbox)

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 连接日志
        log_group = QGroupBox("连接建立日志")
        log_layout = QVBoxLayout()
        self.connection_log = QTextEdit()
        self.connection_log.setFont(QFont("Courier", 9))
        self.connection_log.setMaximumHeight(150)
        log_layout.addWidget(self.connection_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "连接模式测试")

    def _create_signal_tracker_tab(self, parent):
        """创建信号追踪器选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 追踪器说明
        info_label = QLabel(
            "信号追踪器实时监控所有信号的发射情况，\n"
            "包括信号名称、发射次数、时间间隔等信息。"
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        # 追踪日志
        tracker_group = QGroupBox("实时信号追踪")
        tracker_layout = QVBoxLayout()
        self.tracker_log = QTextEdit()
        self.tracker_log.setFont(QFont("Courier", 9))
        tracker_layout.addWidget(self.tracker_log)
        tracker_group.setLayout(tracker_layout)
        layout.addWidget(tracker_group)

        widget.setLayout(layout)
        parent.addTab(widget, "信号追踪器")

    def _create_performance_tab(self, parent):
        """创建性能分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 性能说明
        perf_label = QLabel(
            "性能分析显示不同连接模式的效率对比，\n"
            "包括信号发射频率、处理时间、延迟等指标。"
        )
        perf_label.setWordWrap(True)
        layout.addWidget(perf_label)

        # 性能统计
        stats_group = QGroupBox("性能统计")
        stats_layout = QVBoxLayout()
        self.performance_log = QTextEdit()
        self.performance_log.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.performance_log)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "性能分析")

    def start_test(self):
        """开始测试"""
        # 防止重复启动
        if self.thread and self.thread.isRunning():
            return

        # 清空日志
        self._clear_all_logs()
        self.progress_bar.setValue(0)

        # 准备测试配置
        config = {
            'progress_steps': self.progress_steps_spin.value(),
            'step_delay': self.step_delay_spin.value() / 1000.0,
            'test_high_frequency': self.high_freq_checkbox.isChecked(),
            'high_freq_count': 1000,
            'high_freq_delay': 0.001,
            'test_batch_signals': self.batch_signals_checkbox.isChecked(),
            'batch_size': 10,
            'batch_total': 50
        }

        # 获取选择的连接模式
        connection_mode = self.connection_mode_combo.currentText()

        self._add_connection_log(f"开始测试 - 连接模式: {connection_mode}")
        self._add_connection_log(f"测试配置: {config}")

        # 创建线程和Worker
        self.thread = QThread()
        self.worker = ConnectionTestWorker(config)
        self.worker.moveToThread(self.thread)

        # 根据选择的模式建立连接
        if connection_mode == "标准连接模式":
            msg = SignalPatterns.standard_connections(self.thread, self.worker, self)
        elif connection_mode == "高级连接模式":
            msg = SignalPatterns.advanced_connections(self.thread, self.worker, self)
        elif connection_mode == "队列连接模式":
            msg = SignalPatterns.queued_connections(self.worker, self)

        self._add_connection_log(msg)

        # 添加追踪连接
        self.worker.progress.connect(self._track_progress_signal)
        self.worker.test_signal.connect(self._track_test_signal)
        self.worker.finished.connect(self._track_finished_signal)

        # 启动测试
        self.start_time = time.time()
        self.thread.start()

        # 更新UI状态
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("测试进行中...")

    def stop_test(self):
        """停止测试"""
        if self.worker:
            self.worker.stop()
            self.status_label.setText("正在停止测试...")

    def _track_progress_signal(self, value):
        """追踪进度信号"""
        if self.worker and hasattr(self.worker, 'tracker'):
            track_msg = self.worker.tracker.track_signal(f"progress({value})")
            self._add_tracker_log(track_msg)

        self.progress_bar.setValue(value)
        self.status_label.setText(f"测试进行中... {value}%")

    def _track_test_signal(self, message, value):
        """追踪测试信号"""
        if self.worker and hasattr(self.worker, 'tracker'):
            track_msg = self.worker.tracker.track_signal(f"test({message})")
            self._add_tracker_log(track_msg)

    def _track_finished_signal(self):
        """追踪完成信号"""
        if self.worker and hasattr(self.worker, 'tracker'):
            track_msg = self.worker.tracker.track_signal("finished")
            self._add_tracker_log(track_msg)

        self._show_performance_statistics()
        self._cleanup_resources()

    def _show_performance_statistics(self):
        """显示性能统计"""
        if not self.worker or not hasattr(self.worker, 'tracker'):
            return

        stats = self.worker.tracker.get_statistics()
        elapsed_time = time.time() - self.start_time if self.start_time else 0

        self._add_performance_log("=" * 50)
        self._add_performance_log("性能统计报告")
        self._add_performance_log("=" * 50)
        self._add_performance_log(f"总测试时间: {elapsed_time:.3f}秒")
        self._add_performance_log("")

        for signal_name, stat in stats.items():
            self._add_performance_log(f"信号: {signal_name}")
            self._add_performance_log(f"  发射次数: {stat['count']}")
            self._add_performance_log(f"  总耗时: {stat['total_time']:.3f}秒")
            self._add_performance_log(f"  发射频率: {stat['frequency']:.2f}次/秒")
            self._add_performance_log("")

    def update_progress(self, value):
        """更新进度槽"""
        pass  # 在_track_progress_signal中处理

    def task_completed(self):
        """任务完成槽"""
        self.status_label.setText("测试完成！")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def handle_error(self, error_message):
        """错误处理槽"""
        self.status_label.setText(f"错误: {error_message}")
        self._add_connection_log(f"错误: {error_message}")
        self._cleanup_resources()

    def on_thread_started(self):
        """线程启动槽"""
        self._add_connection_log("QThread已启动")

    def on_thread_finished(self):
        """线程结束槽"""
        self._add_connection_log("QThread已结束")

    def log_error(self, error_message):
        """错误日志槽"""
        self._add_connection_log(f"错误日志: {error_message}")

    def cleanup_on_error(self):
        """错误时清理槽"""
        self._cleanup_resources()

    def clear_logs(self):
        """清空所有日志"""
        self._clear_all_logs()

    def _clear_all_logs(self):
        """清空所有日志"""
        self.connection_log.clear()
        self.tracker_log.clear()
        self.performance_log.clear()

    def _add_connection_log(self, message):
        """添加连接日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.connection_log.append(f"[{timestamp}] {message}")

    def _add_tracker_log(self, message):
        """添加追踪日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.tracker_log.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.tracker_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _add_performance_log(self, message):
        """添加性能日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.performance_log.append(f"[{timestamp}] {message}")

    def _cleanup_resources(self):
        """清理资源"""
        self.thread = None
        self.worker = None
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        if self.thread and self.thread.isRunning():
            self.worker.stop()
            self.thread.quit()
            if not self.thread.wait(3000):
                self.thread.terminate()
                self.thread.wait(1000)
        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = ConnectionTestWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()