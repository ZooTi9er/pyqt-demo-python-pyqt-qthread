#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_07_Debugging_Tools.py - 调试技巧和工具演示

本实验演示PyQt多线程的调试技巧和工具：
1. 线程ID追踪和调试
2. 信号发射和接收追踪
3. 异常堆栈追踪
4. 线程状态监控
5. 性能分析工具
6. 日志系统集成

对应文档：pyqt_qthread_class.md 第五部分：调试技巧 (line 1066-1138)
"""

import sys
import time
import threading
import traceback
import psutil
import os
from collections import defaultdict, deque
from typing import Dict, List, Optional
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTabWidget, QTableWidget,
                            QTableWidgetItem, QHeaderView, QCheckBox, QSpinBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer
from PyQt5.QtGui import QFont, QTextCursor

# ============================================================================
# 调试工具类
# ============================================================================

class ThreadTracker:
    """
    线程追踪器 - 追踪和记录线程信息
    """
    def __init__(self):
        self.main_thread_id = threading.current_thread().ident
        self.thread_info = {}
        self.start_times = {}

    def track_thread_creation(self, thread_id: str, qthread: QThread):
        """追踪线程创建"""
        self.thread_info[thread_id] = {
            'qthread': qthread,
            'python_thread_id': threading.current_thread().ident,
            'qthread_id': id(qthread),
            'creation_time': time.time(),
            'is_running': False
        }
        self.start_times[thread_id] = time.time()

    def track_thread_start(self, thread_id: str):
        """追踪线程启动"""
        if thread_id in self.thread_info:
            self.thread_info[thread_id]['is_running'] = True
            self.thread_info[thread_id]['start_time'] = time.time()

    def track_thread_stop(self, thread_id: str):
        """追踪线程停止"""
        if thread_id in self.thread_info:
            self.thread_info[thread_id]['is_running'] = False
            self.thread_info[thread_id]['stop_time'] = time.time()

    def get_thread_info(self, thread_id: str) -> Optional[dict]:
        """获取线程信息"""
        return self.thread_info.get(thread_id)

    def get_all_thread_info(self) -> Dict[str, dict]:
        """获取所有线程信息"""
        return self.thread_info.copy()

class SignalTracker:
    """
    信号追踪器 - 追踪信号的发射和接收
    """
    def __init__(self):
        self.signal_counts = defaultdict(int)
        self.signal_times = defaultdict(list)
        self.slot_calls = defaultdict(int)
        self.signal_stack = deque(maxlen=100)  # 保存最近的100个信号

    def track_signal_emission(self, signal_name: str, thread_id: str = "unknown"):
        """追踪信号发射"""
        timestamp = time.time()
        self.signal_counts[signal_name] += 1
        self.signal_times[signal_name].append(timestamp)

        # 记录信号历史
        signal_info = {
            'name': signal_name,
            'thread_id': thread_id,
            'timestamp': timestamp,
            'count': self.signal_counts[signal_name]
        }
        self.signal_stack.append(signal_info)

        return f"[Signal] {signal_name} (线程: {thread_id}, 第{self.signal_counts[signal_name]}次)"

    def track_slot_call(self, slot_name: str, signal_name: str = "unknown"):
        """追踪槽函数调用"""
        self.slot_calls[slot_name] += 1
        return f"[Slot] {slot_name} (信号: {signal_name}, 第{self.slot_calls[slot_name]}次)"

    def get_signal_statistics(self) -> Dict[str, dict]:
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
                'frequency': frequency,
                'last_emission': times[-1] if times else None
            }
        return stats

    def get_recent_signals(self, count: int = 20) -> List[dict]:
        """获取最近的信号历史"""
        return list(self.signal_stack)[-count:]

class ExceptionTracker:
    """
    异常追踪器 - 追踪和记录异常信息
    """
    def __init__(self):
        self.exception_history = deque(maxlen=50)
        self.exception_counts = defaultdict(int)

    def track_exception(self, exception: Exception, thread_id: str = "unknown", context: str = ""):
        """追踪异常"""
        timestamp = time.time()
        exception_type = type(exception).__name__
        exception_message = str(exception)
        stack_trace = traceback.format_exc()

        exception_info = {
            'timestamp': timestamp,
            'thread_id': thread_id,
            'type': exception_type,
            'message': exception_message,
            'context': context,
            'stack_trace': stack_trace
        }

        self.exception_history.append(exception_info)
        self.exception_counts[exception_type] += 1

        return f"[Exception] {exception_type}: {exception_message} (线程: {thread_id})"

    def get_exception_summary(self) -> dict:
        """获取异常摘要"""
        summary = {
            'total_exceptions': len(self.exception_history),
            'exception_types': dict(self.exception_counts),
            'recent_exceptions': list(self.exception_history)[-10:]
        }
        return summary

class PerformanceMonitor:
    """
    性能监控器 - 监控系统性能和线程性能
    """
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.performance_history = deque(maxlen=100)
        self.thread_performance = defaultdict(deque)

    def collect_performance_data(self, thread_id: str = None):
        """收集性能数据"""
        try:
            # 系统性能
            cpu_percent = self.process.cpu_percent()
            memory_info = self.process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024

            performance_data = {
                'timestamp': time.time(),
                'cpu_percent': cpu_percent,
                'memory_mb': memory_mb,
                'thread_count': threading.active_count()
            }

            if thread_id:
                # 线程特定性能
                self.thread_performance[thread_id].append(performance_data)
            else:
                # 系统整体性能
                self.performance_history.append(performance_data)

            return performance_data

        except Exception as e:
            return {'error': str(e)}

    def get_performance_summary(self, thread_id: str = None) -> dict:
        """获取性能摘要"""
        if thread_id and thread_id in self.thread_performance:
            data = list(self.thread_performance[thread_id])
        else:
            data = list(self.performance_history)

        if not data:
            return {}

        cpu_values = [d['cpu_percent'] for d in data if 'cpu_percent' in d]
        memory_values = [d['memory_mb'] for d in data if 'memory_mb' in d]

        return {
            'samples': len(data),
            'avg_cpu': sum(cpu_values) / len(cpu_values) if cpu_values else 0,
            'max_cpu': max(cpu_values) if cpu_values else 0,
            'avg_memory': sum(memory_values) / len(memory_values) if memory_values else 0,
            'max_memory': max(memory_values) if memory_values else 0,
            'latest': data[-1] if data else None
        }

# ============================================================================
# 调试Worker类
# ============================================================================

class DebuggingWorker(QObject):
    """
    调试Worker - 集成各种调试工具的Worker
    """
    # 基础信号
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    # 调试信号
    debug_info = pyqtSignal(str)
    signal_info = pyqtSignal(str)
    performance_info = pyqtSignal(str)
    exception_info = pyqtSignal(str)

    def __init__(self, worker_id: str, config: dict):
        super().__init__()
        self.worker_id = worker_id
        self.config = config
        self._is_running = True

        # 初始化调试工具
        self.thread_tracker = ThreadTracker()
        self.signal_tracker = SignalTracker()
        self.exception_tracker = ExceptionTracker()
        self.performance_monitor = PerformanceMonitor()

        # 追踪线程创建
        current_qthread = QThread.currentThread()
        self.thread_tracker.track_thread_creation(worker_id, current_qthread)

    @pyqtSlot()
    def execute(self):
        """执行任务，集成各种调试功能"""
        try:
            # 追踪线程启动
            self.thread_tracker.track_thread_start(self.worker_id)

            # 发送调试信息
            debug_msg = self.thread_tracker.get_thread_info(self.worker_id)
            self.debug_info.emit(f"线程启动信息: {debug_msg}")

            # 执行任务
            self._perform_debugging_task()

            # 追踪线程停止
            self.thread_tracker.track_thread_stop(self.worker_id)

            if self._is_running:
                self.debug_info.emit(f"线程 {self.worker_id} 执行完成")
                self.finished.emit()

        except Exception as e:
            # 追踪异常
            exception_msg = self.exception_tracker.track_exception(
                e, self.worker_id, "Worker.execute"
            )
            self.exception_info.emit(exception_msg)
            self.error.emit(str(e))

    def _perform_debugging_task(self):
        """执行调试任务"""
        total_steps = self.config.get('steps', 100)
        step_delay = self.config.get('delay', 0.01)

        for step in range(1, total_steps + 1):
            if not self._is_running:
                break

            # 追踪进度信号
            signal_msg = self.signal_tracker.track_signal_emission(
                f"progress({step})", self.worker_id
            )
            self.signal_info.emit(signal_msg)

            # 发射进度信号
            self.progress.emit(int((step / total_steps) * 100))

            # 收集性能数据
            if step % 10 == 0:  # 每10步收集一次性能数据
                perf_data = self.performance_monitor.collect_performance_data(self.worker_id)
                if 'error' not in perf_data:
                    perf_msg = (f"性能数据 - CPU: {perf_data['cpu_percent']:.1f}%, "
                               f"内存: {perf_data['memory_mb']:.1f}MB")
                    self.performance_info.emit(perf_msg)

            # 模拟工作
            time.sleep(step_delay)

            # 偶然产生一个异常（如果配置启用）
            if (self.config.get('simulate_exception', False) and
                step == int(total_steps * 0.7)):
                try:
                    raise ValueError("模拟的调试异常")
                except Exception as e:
                    exception_msg = self.exception_tracker.track_exception(
                        e, self.worker_id, f"步骤{step}"
                    )
                    self.exception_info.emit(exception_msg)

    def stop(self):
        """停止任务"""
        self._is_running = False
        self.debug_info.emit(f"线程 {self.worker_id} 收到停止请求")

# ============================================================================
# 主窗口
# ============================================================================

class DebuggingWindow(QMainWindow):
    """
    调试工具演示主窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_07: 调试技巧和工具演示")
        self.setGeometry(100, 100, 1400, 900)

        # 调试工具
        self.global_signal_tracker = SignalTracker()
        self.global_exception_tracker = ExceptionTracker()
        self.global_performance_monitor = PerformanceMonitor()

        # 测试线程
        self.debug_thread = None
        self.debug_worker = None

        # 更新定时器
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_displays)

        # 初始化UI
        self._setup_ui()

        # 启动更新定时器
        self.update_timer.start(1000)  # 每秒更新一次

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("PyQt 多线程调试工具演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：线程追踪
        self._create_thread_tracking_tab(tab_widget)

        # 选项卡2：信号追踪
        self._create_signal_tracking_tab(tab_widget)

        # 选项卡3：异常追踪
        self._create_exception_tracking_tab(tab_widget)

        # 选项卡4：性能监控
        self._create_performance_monitoring_tab(tab_widget)

        # 选项卡5：综合调试
        self._create_comprehensive_debugging_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 控制区域
        control_group = QGroupBox("调试控制")
        control_layout = QVBoxLayout()

        # 配置区域
        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("任务步骤:"))
        self.steps_spin = QSpinBox()
        self.steps_spin.setRange(50, 500)
        self.steps_spin.setValue(200)
        config_layout.addWidget(self.steps_spin)

        config_layout.addWidget(QLabel("步骤延迟(ms):"))
        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(1, 1000)
        self.delay_spin.setValue(20)
        config_layout.addWidget(self.delay_spin)

        self.simulate_exception_checkbox = QCheckBox("模拟异常")
        config_layout.addWidget(self.simulate_exception_checkbox)

        config_layout.addStretch()
        control_layout.addLayout(config_layout)

        # 按钮区域
        button_layout = QHBoxLayout()
        self.start_debugging_button = QPushButton("开始综合调试")
        self.stop_debugging_button = QPushButton("停止调试")
        self.clear_logs_button = QPushButton("清空日志")
        self.export_logs_button = QPushButton("导出调试报告")

        button_layout.addWidget(self.start_debugging_button)
        button_layout.addWidget(self.stop_debugging_button)
        button_layout.addWidget(self.clear_logs_button)
        button_layout.addWidget(self.export_logs_button)

        control_layout.addLayout(button_layout)
        control_group.setLayout(control_layout)
        main_layout.addWidget(control_group)

        # 状态栏
        status_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.status_label = QLabel("准备就绪")
        status_layout.addWidget(QLabel("调试进度:"))
        status_layout.addWidget(self.progress_bar)
        status_layout.addWidget(self.status_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

        # 连接信号
        self.start_debugging_button.clicked.connect(self._start_debugging)
        self.stop_debugging_button.clicked.connect(self._stop_debugging)
        self.clear_logs_button.clicked.connect(self._clear_all_logs)
        self.export_logs_button.clicked.connect(self._export_debug_report)

    def _create_thread_tracking_tab(self, parent):
        """创建线程追踪选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 线程信息显示
        info_group = QGroupBox("线程信息")
        info_layout = QVBoxLayout()
        self.thread_info_text = QTextEdit()
        self.thread_info_text.setFont(QFont("Courier", 9))
        info_layout.addWidget(self.thread_info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        widget.setLayout(layout)
        parent.addTab(widget, "线程追踪")

    def _create_signal_tracking_tab(self, parent):
        """创建信号追踪选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 信号统计
        stats_group = QGroupBox("信号统计")
        stats_layout = QVBoxLayout()
        self.signal_stats_text = QTextEdit()
        self.signal_stats_text.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.signal_stats_text)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "信号追踪")

    def _create_exception_tracking_tab(self, parent):
        """创建异常追踪选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 异常摘要
        summary_group = QGroupBox("异常摘要")
        summary_layout = QVBoxLayout()
        self.exception_summary_text = QTextEdit()
        self.exception_summary_text.setFont(QFont("Courier", 9))
        summary_layout.addWidget(self.exception_summary_text)
        summary_group.setLayout(summary_layout)
        layout.addWidget(summary_group)

        widget.setLayout(layout)
        parent.addTab(widget, "异常追踪")

    def _create_performance_monitoring_tab(self, parent):
        """创建性能监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 性能统计
        perf_group = QGroupBox("性能统计")
        perf_layout = QVBoxLayout()
        self.performance_text = QTextEdit()
        self.performance_text.setFont(QFont("Courier", 9))
        perf_layout.addWidget(self.performance_text)
        perf_group.setLayout(perf_layout)
        layout.addWidget(perf_group)

        widget.setLayout(layout)
        parent.addTab(widget, "性能监控")

    def _create_comprehensive_debugging_tab(self, parent):
        """创建综合调试选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 综合日志
        log_group = QGroupBox("综合调试日志")
        log_layout = QVBoxLayout()
        self.comprehensive_log = QTextEdit()
        self.comprehensive_log.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.comprehensive_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "综合调试")

    # 调试方法
    def _start_debugging(self):
        """开始综合调试"""
        if self.debug_thread and self.debug_thread.isRunning():
            return

        # 准备配置
        config = {
            'steps': self.steps_spin.value(),
            'delay': self.delay_spin.value() / 1000.0,
            'simulate_exception': self.simulate_exception_checkbox.isChecked()
        }

        # 创建调试线程
        self.debug_thread = QThread()
        self.debug_worker = DebuggingWorker("debug_worker_001", config)
        self.debug_worker.moveToThread(self.debug_thread)

        # 建立连接
        self.debug_thread.started.connect(self.debug_worker.execute)
        self.debug_worker.progress.connect(self.progress_bar.setValue)
        self.debug_worker.debug_info.connect(self._add_comprehensive_log)
        self.debug_worker.signal_info.connect(self._add_comprehensive_log)
        self.debug_worker.performance_info.connect(self._add_comprehensive_log)
        self.debug_worker.exception_info.connect(self._add_comprehensive_log)
        self.debug_worker.finished.connect(self.debug_thread.quit)
        self.debug_worker.finished.connect(self.debug_thread.deleteLater)
        self.debug_worker.finished.connect(self.debug_worker.deleteLater)
        self.debug_worker.finished.connect(self._on_debugging_finished)

        # 启动调试
        self.debug_thread.start()
        self.start_debugging_button.setEnabled(False)
        self.stop_debugging_button.setEnabled(True)
        self.status_label.setText("调试进行中...")

    def _stop_debugging(self):
        """停止调试"""
        if self.debug_worker:
            self.debug_worker.stop()
            self.status_label.setText("正在停止调试...")

    def _clear_all_logs(self):
        """清空所有日志"""
        self.thread_info_text.clear()
        self.signal_stats_text.clear()
        self.exception_summary_text.clear()
        self.performance_text.clear()
        self.comprehensive_log.clear()

    def _export_debug_report(self):
        """导出调试报告"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"debug_report_{timestamp}.txt"

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("PyQt 多线程调试报告\n")
                f.write("=" * 50 + "\n")
                f.write(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")

                # 线程信息
                f.write("线程信息:\n")
                f.write("-" * 30 + "\n")
                f.write(self.thread_info_text.toPlainText())
                f.write("\n")

                # 信号统计
                f.write("信号统计:\n")
                f.write("-" * 30 + "\n")
                f.write(self.signal_stats_text.toPlainText())
                f.write("\n")

                # 异常信息
                f.write("异常信息:\n")
                f.write("-" * 30 + "\n")
                f.write(self.exception_summary_text.toPlainText())
                f.write("\n")

                # 性能信息
                f.write("性能信息:\n")
                f.write("-" * 30 + "\n")
                f.write(self.performance_text.toPlainText())
                f.write("\n")

                # 综合日志
                f.write("综合调试日志:\n")
                f.write("-" * 30 + "\n")
                f.write(self.comprehensive_log.toPlainText())

            self.status_label.setText(f"调试报告已导出到: {filename}")
            self._add_comprehensive_log(f"✓ 调试报告已导出到: {filename}")

        except Exception as e:
            self.status_label.setText(f"导出失败: {str(e)}")
            self._add_comprehensive_log(f"✗ 导出失败: {str(e)}")

    def _update_displays(self):
        """更新所有显示"""
        self._update_thread_display()
        self._update_signal_display()
        self._update_exception_display()
        self._update_performance_display()

    def _update_thread_display(self):
        """更新线程显示"""
        if self.debug_worker:
            info = self.debug_worker.thread_tracker.get_all_thread_info()
            if info:
                info_text = "线程追踪信息:\n"
                for thread_id, data in info.items():
                    info_text += f"线程ID: {thread_id}\n"
                    info_text += f"  QThread ID: {data['qthread_id']}\n"
                    info_text += f"  Python线程ID: {data['python_thread_id']}\n"
                    info_text += f"  状态: {'运行中' if data['is_running'] else '已停止'}\n"
                    if 'start_time' in data:
                        runtime = time.time() - data['start_time']
                        info_text += f"  运行时间: {runtime:.2f}秒\n"
                    info_text += "\n"
                self.thread_info_text.setText(info_text)

    def _update_signal_display(self):
        """更新信号显示"""
        # 更新全局信号统计
        stats = self.global_signal_tracker.get_signal_statistics()
        if stats:
            stats_text = "全局信号统计:\n"
            for signal_name, data in stats.items():
                stats_text += f"信号: {signal_name}\n"
                stats_text += f"  发射次数: {data['count']}\n"
                stats_text += f"  发射频率: {data['frequency']:.2f}次/秒\n"
                if data['last_emission']:
                    elapsed = time.time() - data['last_emission']
                    stats_text += f"  距离上次发射: {elapsed:.2f}秒\n"
                stats_text += "\n"
            self.signal_stats_text.setText(stats_text)

    def _update_exception_display(self):
        """更新异常显示"""
        summary = self.global_exception_tracker.get_exception_summary()
        summary_text = f"异常追踪摘要:\n"
        summary_text += f"总异常数: {summary['total_exceptions']}\n\n"

        if summary['exception_types']:
            summary_text += "异常类型统计:\n"
            for exc_type, count in summary['exception_types'].items():
                summary_text += f"  {exc_type}: {count}次\n"
            summary_text += "\n"

        if summary['recent_exceptions']:
            summary_text += "最近的异常:\n"
            for exc in summary['recent_exceptions'][-5:]:
                summary_text += f"时间: {time.strftime('%H:%M:%S', time.localtime(exc['timestamp']))}\n"
                summary_text += f"类型: {exc['type']}\n"
                summary_text += f"消息: {exc['message']}\n"
                if exc['context']:
                    summary_text += f"上下文: {exc['context']}\n"
                summary_text += "\n"

        self.exception_summary_text.setText(summary_text)

    def _update_performance_display(self):
        """更新性能显示"""
        # 收集系统性能数据
        perf_data = self.global_performance_monitor.collect_performance_data()
        if 'error' not in perf_data:
            perf_summary = self.global_performance_monitor.get_performance_summary()
            perf_text = "系统性能监控:\n"
            perf_text += f"样本数: {perf_summary['samples']}\n"
            perf_text += f"平均CPU使用率: {perf_summary['avg_cpu']:.1f}%\n"
            perf_text += f"最大CPU使用率: {perf_summary['max_cpu']:.1f}%\n"
            perf_text += f"平均内存使用: {perf_summary['avg_memory']:.1f}MB\n"
            perf_text += f"最大内存使用: {perf_summary['max_memory']:.1f}MB\n"
            perf_text += f"当前活跃线程数: {perf_summary['latest']['thread_count'] if perf_summary['latest'] else 'N/A'}\n"

            self.performance_text.setText(perf_text)

    # 信号处理方法
    def _add_comprehensive_log(self, message):
        """添加综合日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.comprehensive_log.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.comprehensive_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _on_debugging_finished(self):
        """调试完成处理"""
        self.status_label.setText("调试完成")
        self.start_debugging_button.setEnabled(True)
        self.stop_debugging_button.setEnabled(False)

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        if self.debug_thread and self.debug_thread.isRunning():
            self.debug_worker.stop()
            self.debug_thread.quit()
            if not self.debug_thread.wait(3000):
                self.debug_thread.terminate()
                self.debug_thread.wait(1000)
        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = DebuggingWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()