#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_04_Lifecycle_Management.py - 线程生命周期管理演示

本实验演示PyQt多线程的生命周期管理：
1. 线程生命周期管理器的设计
2. 自动资源清理机制
3. 线程状态监控和追踪
4. 批量线程管理
5. 安全退出和超时处理

对应文档：pyqt_qthread_class.md 第四部分：生命周期管理模式 (line 803-901)
"""

import sys
import time
import threading
from typing import Dict, List, Optional
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer
from PyQt5.QtGui import QFont

class LifecycleWorker(QObject):
    """
    生命周期管理Worker - 演示完整的生命周期
    """
    # 信号定义
    progress = pyqtSignal(str, int)        # (线程ID, 进度)
    finished = pyqtSignal(str)             # (线程ID)
    error = pyqtSignal(str, str)           # (线程ID, 错误信息)
    status_changed = pyqtSignal(str, str)  # (线程ID, 状态)

    def __init__(self, thread_id: str, task_config: dict):
        super().__init__()
        self.thread_id = thread_id
        self.task_config = task_config
        self._is_running = True

    @pyqtSlot()
    def execute(self):
        """执行任务"""
        try:
            self.status_changed.emit(self.thread_id, "running")

            total_steps = self.task_config.get('steps', 50)
            step_delay = self.task_config.get('delay', 0.05)

            for step in range(1, total_steps + 1):
                if not self._is_running:
                    break

                time.sleep(step_delay)
                progress = int((step / total_steps) * 100)
                self.progress.emit(self.thread_id, progress)

            if self._is_running:
                self.status_changed.emit(self.thread_id, "completed")
                self.finished.emit(self.thread_id)

        except Exception as e:
            self.status_changed.emit(self.thread_id, "error")
            self.error.emit(self.thread_id, str(e))

    def stop(self):
        """停止任务"""
        self._is_running = False

class ThreadLifecycleManager(QObject):
    """
    线程生命周期管理器
    确保资源的正确创建和清理
    """

    # 信号定义
    thread_status_changed = pyqtSignal(str, str, dict)  # (thread_id, status, info)
    manager_status_changed = pyqtSignal(str)             # (status_message)

    def __init__(self):
        super().__init__()
        self.active_threads: Dict[str, dict] = {}  # 活跃线程字典
        self.thread_counter = 0                      # 线程计数器
        self.max_threads = 10                        # 最大线程数

    def create_managed_thread(self, worker_class, *args, **kwargs):
        """
        创建受管理的线程
        返回线程ID，便于后续管理
        """
        if len(self.active_threads) >= self.max_threads:
            raise ValueError(f"已达到最大线程数限制: {self.max_threads}")

        thread_id = f"thread_{self.thread_counter:03d}"
        self.thread_counter += 1

        # 创建线程和Worker
        thread = QThread()
        worker = worker_class(thread_id, *args, **kwargs)
        worker.moveToThread(thread)

        # 设置生命周期管理
        self._setup_lifecycle(thread, worker, thread_id)

        # 存储引用
        self.active_threads[thread_id] = {
            'thread': thread,
            'worker': worker,
            'status': 'created',
            'created_at': time.time(),
            'config': kwargs.get('task_config', {}),
            'start_time': None,
            'end_time': None
        }

        self.manager_status_changed.emit(f"创建线程: {thread_id}")
        return thread_id

    def _setup_lifecycle(self, thread: QThread, worker: QObject, thread_id: str):
        """设置线程生命周期管理"""
        # 启动时更新状态
        thread.started.connect(
            lambda: self._update_thread_status(thread_id, 'running')
        )

        # Worker状态变化
        if hasattr(worker, 'status_changed'):
            worker.status_changed.connect(
                lambda tid, status: self._update_thread_status(tid, status)
            )

        # 完成时清理资源
        if hasattr(worker, 'finished'):
            worker.finished.connect(
                lambda tid: self._cleanup_thread(tid)
            )

        # 错误时也要清理
        if hasattr(worker, 'error'):
            worker.error.connect(
                lambda tid, msg: self._cleanup_thread_on_error(tid, msg)
            )

        # 进度更新
        if hasattr(worker, 'progress'):
            worker.progress.connect(
                lambda tid, progress: self._update_thread_progress(tid, progress)
            )

    def start_thread(self, thread_id: str):
        """启动指定线程"""
        if thread_id not in self.active_threads:
            raise ValueError(f"线程不存在: {thread_id}")

        thread_info = self.active_threads[thread_id]
        thread_info['start_time'] = time.time()

        # 建立启动连接
        thread_info['thread'].started.connect(thread_info['worker'].execute)
        thread_info['thread'].finished.connect(thread_info['thread'].deleteLater)
        thread_info['worker'].finished.connect(thread_info['worker'].deleteLater)

        # 启动线程
        thread_info['thread'].start()
        self.manager_status_changed.emit(f"启动线程: {thread_id}")

    def stop_thread(self, thread_id: str):
        """停止指定线程"""
        if thread_id not in self.active_threads:
            return

        thread_info = self.active_threads[thread_id]

        # 请求停止
        if hasattr(thread_info['worker'], 'stop'):
            thread_info['worker'].stop()

        # 等待一段时间后强制清理
        QTimer.singleShot(3000, lambda: self._cleanup_thread(thread_id))
        self.manager_status_changed.emit(f"请求停止线程: {thread_id}")

    def stop_all_threads(self):
        """停止所有活跃线程"""
        for thread_id in list(self.active_threads.keys()):
            self.stop_thread(thread_id)
        self.manager_status_changed.emit("请求停止所有线程")

    def _update_thread_status(self, thread_id: str, status: str):
        """更新线程状态"""
        if thread_id in self.active_threads:
            self.active_threads[thread_id]['status'] = status

            # 发送状态变化信号
            thread_info = self.active_threads[thread_id]
            self.thread_status_changed.emit(thread_id, status, thread_info)

    def _update_thread_progress(self, thread_id: str, progress: int):
        """更新线程进度"""
        if thread_id in self.active_threads:
            self.active_threads[thread_id]['progress'] = progress

    def _cleanup_thread(self, thread_id: str):
        """清理线程资源"""
        if thread_id not in self.active_threads:
            return

        thread_info = self.active_threads[thread_id]
        thread_info['end_time'] = time.time()
        thread_info['status'] = 'completed'

        # 安全清理
        if thread_info['thread'].isRunning():
            thread_info['thread'].quit()
            thread_info['thread'].wait(3000)

        # 计算执行时间
        if thread_info['start_time'] and thread_info['end_time']:
            execution_time = thread_info['end_time'] - thread_info['start_time']
            thread_info['execution_time'] = execution_time

        # 发送完成信号
        self.thread_status_changed.emit(thread_id, 'completed', thread_info)

        # 延迟删除，确保信号发送完成
        QTimer.singleShot(100, lambda: self._remove_thread(thread_id))

    def _cleanup_thread_on_error(self, thread_id: str, error_msg: str):
        """错误时清理线程"""
        if thread_id in self.active_threads:
            self.active_threads[thread_id]['status'] = 'error'
            self.active_threads[thread_id]['error'] = error_msg
            self._cleanup_thread(thread_id)

    def _remove_thread(self, thread_id: str):
        """从管理器中移除线程"""
        if thread_id in self.active_threads:
            del self.active_threads[thread_id]
            self.manager_status_changed.emit(f"清理完成: {thread_id}")

    def get_thread_statistics(self) -> dict:
        """获取线程统计信息"""
        stats = {
            'total_created': self.thread_counter,
            'active_count': len(self.active_threads),
            'completed_count': 0,
            'error_count': 0
        }

        for thread_info in self.active_threads.values():
            if thread_info['status'] == 'completed':
                stats['completed_count'] += 1
            elif thread_info['status'] == 'error':
                stats['error_count'] += 1

        return stats

class LifecycleManagementWindow(QMainWindow):
    """
    生命周期管理演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_04: 线程生命周期管理演示")
        self.setGeometry(100, 100, 1200, 800)

        # 生命周期管理器
        self.manager = ThreadLifecycleManager()

        # 初始化UI
        self._setup_ui()

        # 设置定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_display)
        self.update_timer.start(100)  # 每100ms更新一次

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("线程生命周期管理演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：线程管理
        self._create_thread_management_tab(tab_widget)

        # 选项卡2：状态监控
        self._create_status_monitor_tab(tab_widget)

        # 选项卡3：统计分析
        self._create_statistics_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        status_layout.addWidget(self.status_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

        # 连接管理器信号
        self.manager.thread_status_changed.connect(self._on_thread_status_changed)
        self.manager.manager_status_changed.connect(self._on_manager_status_changed)

    def _create_thread_management_tab(self, parent):
        """创建线程管理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 创建控制区域
        control_group = QGroupBox("线程控制")
        control_layout = QVBoxLayout()

        # 线程配置
        config_layout = QHBoxLayout()
        config_layout.addWidget(QLabel("任务步骤:"))
        self.steps_spin = QSpinBox()
        self.steps_spin.setRange(10, 200)
        self.steps_spin.setValue(50)
        config_layout.addWidget(self.steps_spin)

        config_layout.addWidget(QLabel("步骤延迟(ms):"))
        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(10, 1000)
        self.delay_spin.setValue(50)
        config_layout.addWidget(self.delay_spin)

        config_layout.addWidget(QLabel("线程数量:"))
        self.thread_count_spin = QSpinBox()
        self.thread_count_spin.setRange(1, 10)
        self.thread_count_spin.setValue(3)
        config_layout.addWidget(self.thread_count_spin)

        config_layout.addStretch()
        control_layout.addLayout(config_layout)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.create_button = QPushButton("创建线程")
        self.start_button = QPushButton("启动线程")
        self.stop_button = QPushButton("停止线程")
        self.stop_all_button = QPushButton("停止所有")
        self.cleanup_button = QPushButton("清理资源")

        button_layout.addWidget(self.create_button)
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.stop_all_button)
        button_layout.addWidget(self.cleanup_button)

        control_layout.addLayout(button_layout)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 线程列表
        list_group = QGroupBox("活跃线程列表")
        list_layout = QVBoxLayout()
        self.thread_table = QTableWidget()
        self.thread_table.setColumnCount(6)
        self.thread_table.setHorizontalHeaderLabels([
            "线程ID", "状态", "进度", "创建时间", "运行时间", "配置"
        ])
        self.thread_table.horizontalHeader().setStretchLastSection(True)
        list_layout.addWidget(self.thread_table)
        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        widget.setLayout(layout)
        parent.addTab(widget, "线程管理")

        # 连接控制按钮信号
        self.create_button.clicked.connect(self._create_threads)
        self.start_button.clicked.connect(self._start_threads)
        self.stop_button.clicked.connect(self._stop_selected_thread)
        self.stop_all_button.clicked.connect(self._stop_all_threads)
        self.cleanup_button.clicked.connect(self._cleanup_resources)

    def _create_status_monitor_tab(self, parent):
        """创建状态监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 监控日志
        monitor_group = QGroupBox("实时状态监控")
        monitor_layout = QVBoxLayout()
        self.monitor_log = QTextEdit()
        self.monitor_log.setFont(QFont("Courier", 9))
        monitor_layout.addWidget(self.monitor_log)
        monitor_group.setLayout(monitor_layout)
        layout.addWidget(monitor_group)

        widget.setLayout(layout)
        parent.addTab(widget, "状态监控")

    def _create_statistics_tab(self, parent):
        """创建统计分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 统计信息
        stats_group = QGroupBox("线程统计信息")
        stats_layout = QVBoxLayout()
        self.stats_text = QTextEdit()
        self.stats_text.setFont(QFont("Courier", 10))
        stats_layout.addWidget(self.stats_text)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        widget.setLayout(layout)
        parent.addTab(widget, "统计分析")

    def _create_threads(self):
        """创建线程"""
        try:
            count = self.thread_count_spin.value()
            task_config = {
                'steps': self.steps_spin.value(),
                'delay': self.delay_spin.value() / 1000.0
            }

            for i in range(count):
                thread_id = self.manager.create_managed_thread(
                    LifecycleWorker, task_config=task_config
                )
                self._add_monitor_log(f"创建线程: {thread_id}")

        except Exception as e:
            self._add_monitor_log(f"创建线程失败: {str(e)}")

    def _start_threads(self):
        """启动所有创建的线程"""
        for thread_id in list(self.manager.active_threads.keys()):
            if self.manager.active_threads[thread_id]['status'] == 'created':
                self.manager.start_thread(thread_id)

    def _stop_selected_thread(self):
        """停止选中的线程"""
        current_row = self.thread_table.currentRow()
        if current_row >= 0:
            thread_id_item = self.thread_table.item(current_row, 0)
            if thread_id_item:
                thread_id = thread_id_item.text()
                self.manager.stop_thread(thread_id)

    def _stop_all_threads(self):
        """停止所有线程"""
        self.manager.stop_all_threads()

    def _cleanup_resources(self):
        """清理资源"""
        self.manager.stop_all_threads()
        # 等待所有线程完成
        time.sleep(1)
        self._add_monitor_log("资源清理完成")

    def _update_display(self):
        """更新显示"""
        self._update_thread_table()
        self._update_statistics()

    def _update_thread_table(self):
        """更新线程表格"""
        self.thread_table.setRowCount(0)

        for thread_id, thread_info in self.manager.active_threads.items():
            row = self.thread_table.rowCount()
            self.thread_table.insertRow(row)

            # 线程ID
            self.thread_table.setItem(row, 0, QTableWidgetItem(thread_id))

            # 状态
            status = thread_info.get('status', 'unknown')
            status_item = QTableWidgetItem(status)
            if status == 'running':
                status_item.setBackground(Qt.green)
            elif status == 'completed':
                status_item.setBackground(Qt.blue)
            elif status == 'error':
                status_item.setBackground(Qt.red)
            self.thread_table.setItem(row, 1, status_item)

            # 进度
            progress = thread_info.get('progress', 0)
            self.thread_table.setItem(row, 2, QTableWidgetItem(f"{progress}%"))

            # 创建时间
            created_at = thread_info.get('created_at', 0)
            created_time = time.strftime("%H:%M:%S", time.localtime(created_at))
            self.thread_table.setItem(row, 3, QTableWidgetItem(created_time))

            # 运行时间
            start_time = thread_info.get('start_time')
            if start_time:
                runtime = time.time() - start_time
                self.thread_table.setItem(row, 4, QTableWidgetItem(f"{runtime:.2f}s"))
            else:
                self.thread_table.setItem(row, 4, QTableWidgetItem("-"))

            # 配置
            config = thread_info.get('config', {})
            config_str = f"步骤:{config.get('steps', 'N/A')}"
            self.thread_table.setItem(row, 5, QTableWidgetItem(config_str))

    def _update_statistics(self):
        """更新统计信息"""
        stats = self.manager.get_thread_statistics()

        stats_text = "线程统计报告\n"
        stats_text += "=" * 40 + "\n"
        stats_text += f"总创建线程数: {stats['total_created']}\n"
        stats_text += f"当前活跃线程: {stats['active_count']}\n"
        stats_text += f"已完成线程: {stats['completed_count']}\n"
        stats_text += f"错误线程数: {stats['error_count']}\n"
        stats_text += "\n"

        # 添加详细线程信息
        stats_text += "活跃线程详情:\n"
        stats_text += "-" * 40 + "\n"

        for thread_id, thread_info in self.manager.active_threads.items():
            status = thread_info.get('status', 'unknown')
            progress = thread_info.get('progress', 0)
            stats_text += f"{thread_id}: {status} ({progress}%)\n"

        self.stats_text.setText(stats_text)

    def _on_thread_status_changed(self, thread_id: str, status: str, info: dict):
        """线程状态变化处理"""
        self._add_monitor_log(f"线程状态变化: {thread_id} -> {status}")

        if status == 'completed':
            execution_time = info.get('execution_time', 0)
            self._add_monitor_log(f"  线程完成，耗时: {execution_time:.2f}秒")
        elif status == 'error':
            error_msg = info.get('error', '未知错误')
            self._add_monitor_log(f"  线程错误: {error_msg}")

    def _on_manager_status_changed(self, message: str):
        """管理器状态变化处理"""
        self.status_label.setText(message)

    def _add_monitor_log(self, message: str):
        """添加监控日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.monitor_log.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.monitor_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        self.manager.stop_all_threads()
        time.sleep(1)  # 等待清理完成
        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = LifecycleManagementWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()