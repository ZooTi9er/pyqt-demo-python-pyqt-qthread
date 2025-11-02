#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第3.5课：企业级多线程GUI应用 - 完整的任务管理系统
=========================================================

这是一个企业级的多线程GUI示例，展示了完整的后台任务管理，包括：
- 进度更新和状态监控
- 暂停/恢复/停止功能
- 错误处理和异常恢复
- 资源管理和线程清理
- 日志系统和历史记录
- 任务队列和批量处理

学习目标：
1. 掌握完整的多线程任务管理
2. 理解企业级应用的架构设计
3. 学会处理复杂的线程间通信
4. 掌握错误处理和资源清理的最佳实践

核心比喻：专业餐厅管理系统
- 任务调度器 = 餐厅经理
- 工作线程 = 专业厨师团队
- 任务队列 = 订单系统
- 错误处理 = 紧急情况处理
- 日志系统 = 餐厅运营记录
"""

import sys
import time
import random
import threading
from datetime import datetime
from enum import Enum
from typing import List, Optional, Callable

from PyQt5.QtCore import (
    QObject, pyqtSignal, QThread, QTimer, QMutex, QMutexLocker,
    QWaitCondition, QCoreApplication
)
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QTextEdit, QProgressBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QSplitter, QGroupBox, QCheckBox, QSpinBox,
    QTabWidget, QStatusBar, QMenuBar, QAction, QMessageBox
)
from PyQt5.QtGui import QFont, QTextCursor, QIcon, QPixmap
from PyQt5.QtCore import Qt


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "待执行"
    RUNNING = "执行中"
    PAUSED = "已暂停"
    COMPLETED = "已完成"
    FAILED = "失败"
    CANCELLED = "已取消"


class TaskType(Enum):
    """任务类型枚举"""
    DATA_PROCESSING = "数据处理"
    FILE_DOWNLOAD = "文件下载"
    IMAGE_ANALYSIS = "图像分析"
    REPORT_GENERATION = "报告生成"


class Task:
    """任务数据类"""
    def __init__(self, task_id: str, task_type: TaskType, name: str, duration: int):
        self.task_id = task_id
        self.task_type = task_type
        self.name = name
        self.duration = duration
        self.status = TaskStatus.PENDING
        self.progress = 0
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self.error_message: Optional[str] = None
        self.result: Optional[str] = None

    def to_dict(self):
        """转换为字典格式，用于表格显示"""
        return {
            'id': self.task_id,
            'name': self.name,
            'type': self.task_type.value,
            'status': self.status.value,
            'progress': f"{self.progress}%",
            'duration': f"{self.duration}s"
        }


class EnterpriseWorker(QObject):
    """
    企业级工作线程 - 专业厨师

    特点：
    1. 继承自QObject，支持moveToThread模式
    2. 完整的状态管理（运行/暂停/恢复/停止）
    3. 错误处理和异常恢复机制
    4. 支持多种任务类型
    5. 详细的进度报告和日志
    """

    # 信号定义 - 厨师与经理的通讯系统
    task_started = pyqtSignal(str)           # 任务开始
    task_progress = pyqtSignal(str, int)     # 进度更新
    task_paused = pyqtSignal(str)            # 任务暂停
    task_resumed = pyqtSignal(str)           # 任务恢复
    task_completed = pyqtSignal(str, str)    # 任务完成
    task_failed = pyqtSignal(str, str)       # 任务失败
    task_cancelled = pyqtSignal(str)         # 任务取消
    log_message = pyqtSignal(str, str)       # 日志消息

    def __init__(self):
        super().__init__()
        self._current_task: Optional[Task] = None
        self._is_running = False
        self._is_paused = False
        self._should_stop = False

        # 线程安全机制
        self._mutex = QMutex()
        self._pause_condition = QWaitCondition()

        # 性能统计
        self._tasks_completed = 0
        self._tasks_failed = 0
        self._total_work_time = 0

    def execute_task(self, task: Task):
        """
        执行任务 - 厨师开始烹饪

        Args:
            task: 要执行的任务
        """
        with QMutexLocker(self._mutex):
            if self._current_task is not None:
                self.log_message.emit("警告", f"已有任务在执行，拒绝新任务: {task.task_id}")
                return

            self._current_task = task
            self._is_running = True
            self._is_paused = False
            self._should_stop = False

        # 发射任务开始信号
        task.status = TaskStatus.RUNNING
        task.start_time = datetime.now()
        self.task_started.emit(task.task_id)
        self.log_message.emit("信息", f"开始执行任务: {task.name} ({task.task_type.value})")

        try:
            # 模拟任务执行过程
            self._simulate_task_execution(task)

            # 任务成功完成
            if not self._should_stop:
                task.status = TaskStatus.COMPLETED
                task.end_time = datetime.now()
                task.result = f"任务 '{task.name}' 成功完成"

                self._tasks_completed += 1
                self.task_completed.emit(task.task_id, task.result)
                self.log_message.emit("成功", f"任务完成: {task.name}")

        except Exception as e:
            # 任务执行失败
            task.status = TaskStatus.FAILED
            task.end_time = datetime.now()
            task.error_message = str(e)

            self._tasks_failed += 1
            self.task_failed.emit(task.task_id, task.error_message)
            self.log_message.emit("错误", f"任务失败: {task.name} - {str(e)}")

        finally:
            with QMutexLocker(self._mutex):
                self._is_running = False
                self._current_task = None

    def _simulate_task_execution(self, task: Task):
        """
        模拟任务执行过程

        根据不同的任务类型执行不同的模拟逻辑
        """
        total_steps = 100
        step_duration = task.duration / total_steps

        for step in range(1, total_steps + 1):
            # 检查是否应该停止
            if self._should_stop:
                task.status = TaskStatus.CANCELLED
                task.end_time = datetime.now()
                self.task_cancelled.emit(task.task_id)
                self.log_message.emit("信息", f"任务已取消: {task.name}")
                return

            # 检查是否暂停
            with QMutexLocker(self._mutex):
                while self._is_paused and not self._should_stop:
                    self._pause_condition.wait(self._mutex)

            # 模拟不同类型的工作
            if task.task_type == TaskType.DATA_PROCESSING:
                self._simulate_data_processing(step)
            elif task.task_type == TaskType.FILE_DOWNLOAD:
                self._simulate_file_download(step)
            elif task.task_type == TaskType.IMAGE_ANALYSIS:
                self._simulate_image_analysis(step)
            elif task.task_type == TaskType.REPORT_GENERATION:
                self._simulate_report_generation(step)

            # 更新进度
            task.progress = step
            self.task_progress.emit(task.task_id, step)

            # 每10%记录一次日志
            if step % 10 == 0:
                self.log_message.emit("进度", f"{task.name}: {step}%")

            # 模拟工作耗时
            time.sleep(step_duration)

            # 随机错误（5%概率）
            if random.random() < 0.05:
                raise Exception(f"随机错误发生在 {step}% 进度")

    def _simulate_data_processing(self, step: int):
        """模拟数据处理"""
        # 模拟CPU密集型操作
        _ = sum(i * i for i in range(1000))

    def _simulate_file_download(self, step: int):
        """模拟文件下载"""
        # 模拟网络I/O操作
        time.sleep(0.001)

    def _simulate_image_analysis(self, step: int):
        """模拟图像分析"""
        # 模拟图像处理算法
        if step % 20 == 0:
            time.sleep(0.01)

    def _simulate_report_generation(self, step: int):
        """模拟报告生成"""
        # 模拟文本生成和格式化
        if step % 25 == 0:
            time.sleep(0.005)

    def pause_task(self):
        """暂停当前任务"""
        with QMutexLocker(self._mutex):
            if self._is_running and not self._is_paused:
                self._is_paused = True
                if self._current_task:
                    self._current_task.status = TaskStatus.PAUSED
                    self.task_paused.emit(self._current_task.task_id)
                    self.log_message.emit("信息", f"任务已暂停: {self._current_task.name}")

    def resume_task(self):
        """恢复当前任务"""
        with QMutexLocker(self._mutex):
            if self._is_running and self._is_paused:
                self._is_paused = False
                if self._current_task:
                    self._current_task.status = TaskStatus.RUNNING
                    self.task_resumed.emit(self._current_task.task_id)
                    self.log_message.emit("信息", f"任务已恢复: {self._current_task.name}")
                self._pause_condition.wakeAll()

    def stop_task(self):
        """停止当前任务"""
        with QMutexLocker(self._mutex):
            if self._is_running:
                self._should_stop = True
                self._is_paused = False
                self._pause_condition.wakeAll()
                if self._current_task:
                    self.log_message.emit("信息", f"正在停止任务: {self._current_task.name}")

    def get_statistics(self) -> dict:
        """获取工作统计信息"""
        return {
            'tasks_completed': self._tasks_completed,
            'tasks_failed': self._tasks_failed,
            'total_work_time': self._total_work_time,
            'is_running': self._is_running,
            'is_paused': self._is_paused
        }


class TaskManager(QObject):
    """
    任务管理器 - 餐厅经理

    负责：
    1. 任务队列管理
    2. 工作线程调度
    3. 资源分配和回收
    4. 性能监控
    """

    # 信号定义
    task_queue_updated = pyqtSignal(int)     # 任务队列更新
    worker_status_changed = pyqtSignal(bool) # 工作线程状态变化

    def __init__(self):
        super().__init__()
        self._task_queue: List[Task] = []
        self._worker_thread = QThread()
        self._worker = EnterpriseWorker()
        self._current_task_id: Optional[str] = None

        # 设置工作线程
        self._worker.moveToThread(self._worker_thread)
        self._setup_connections()

        # 启动工作线程
        self._worker_thread.start()

        # 任务ID计数器
        self._task_counter = 1000

    def _setup_connections(self):
        """建立信号槽连接"""
        # 工作线程信号连接
        self._worker.task_started.connect(self._on_task_started)
        self._worker.task_progress.connect(self._on_task_progress)
        self._worker.task_completed.connect(self._on_task_completed)
        self._worker.task_failed.connect(self._on_task_failed)
        self._worker.task_cancelled.connect(self._on_task_cancelled)
        self._worker.task_paused.connect(self._on_task_paused)
        self._worker.task_resumed.connect(self._on_task_resumed)
        self._worker.log_message.connect(self._on_log_message)

        # 线程管理
        self._worker_thread.finished.connect(self._worker.deleteLater)

    def add_task(self, task_type: TaskType, name: str, duration: int) -> str:
        """
        添加新任务到队列

        Returns:
            str: 任务ID
        """
        task_id = f"TASK_{self._task_counter:04d}"
        self._task_counter += 1

        task = Task(task_id, task_type, name, duration)
        self._task_queue.append(task)

        self.task_queue_updated.emit(len(self._task_queue))
        return task_id

    def start_next_task(self) -> bool:
        """
        开始执行队列中的下一个任务

        Returns:
            bool: 是否成功开始任务
        """
        if not self._task_queue:
            return False

        if self._worker._is_running:
            return False

        task = self._task_queue.pop(0)
        self._current_task_id = task.task_id

        # 使用QTimer延迟执行，避免直接跨线程调用
        QTimer.singleShot(0, lambda: self._worker.execute_task(task))

        self.task_queue_updated.emit(len(self._task_queue))
        self.worker_status_changed.emit(True)
        return True

    def pause_current_task(self):
        """暂停当前任务"""
        self._worker.pause_task()

    def resume_current_task(self):
        """恢复当前任务"""
        self._worker.resume_task()

    def stop_current_task(self):
        """停止当前任务"""
        self._worker.stop_task()

    def get_task_queue(self) -> List[Task]:
        """获取任务队列"""
        return self._task_queue.copy()

    def get_worker_statistics(self) -> dict:
        """获取工作线程统计信息"""
        return self._worker.get_statistics()

    def cleanup(self):
        """清理资源"""
        if self._worker_thread.isRunning():
            self._worker.stop_task()
            self._worker_thread.quit()
            self._worker_thread.wait(3000)

    # 信号处理方法
    def _on_task_started(self, task_id: str):
        self._current_task_id = task_id

    def _on_task_progress(self, task_id: str, progress: int):
        pass  # 主窗口会处理这些信号

    def _on_task_completed(self, task_id: str, result: str):
        self._current_task_id = None
        self.worker_status_changed.emit(False)
        # 自动开始下一个任务
        QTimer.singleShot(1000, self.start_next_task)

    def _on_task_failed(self, task_id: str, error: str):
        self._current_task_id = None
        self.worker_status_changed.emit(False)

    def _on_task_cancelled(self, task_id: str):
        self._current_task_id = None
        self.worker_status_changed.emit(False)

    def _on_task_paused(self, task_id: str):
        pass

    def _on_task_resumed(self, task_id: str):
        pass

    def _on_log_message(self, level: str, message: str):
        pass  # 主窗口会处理这些信号


class EnterpriseMainWindow(QWidget):
    """
    企业级主窗口 - 餐厅管理系统

    功能：
    1. 任务管理界面
    2. 实时监控面板
    3. 日志查看器
    4. 统计分析
    5. 系统设置
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("企业级多线程任务管理系统")
        self.setGeometry(100, 100, 1200, 800)

        # 创建组件
        self.task_manager = TaskManager()
        self.task_history: List[Task] = []

        # 设置界面
        self._setup_ui()
        self._setup_connections()
        self._setup_menu()

        # 启动状态更新定时器
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._update_status)
        self._status_timer.start(500)  # 每500ms更新一次

    def _setup_ui(self):
        """设置用户界面"""
        main_layout = QVBoxLayout()

        # 创建标题
        title_label = QLabel("🏢 企业级多线程任务管理系统")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建标签页
        self.tab_widget = QTabWidget()

        # 任务管理标签页
        self.task_management_tab = self._create_task_management_tab()
        self.tab_widget.addTab(self.task_management_tab, "📋 任务管理")

        # 监控面板标签页
        self.monitoring_tab = self._create_monitoring_tab()
        self.tab_widget.addTab(self.monitoring_tab, "📊 实时监控")

        # 日志查看器标签页
        self.log_tab = self._create_log_tab()
        self.tab_widget.addTab(self.log_tab, "📝 日志查看")

        # 统计分析标签页
        self.statistics_tab = self._create_statistics_tab()
        self.tab_widget.addTab(self.statistics_tab, "📈 统计分析")

        main_layout.addWidget(self.tab_widget)

        # 创建状态栏
        self.status_bar = QStatusBar()
        self.status_bar.showMessage("系统就绪")
        main_layout.addWidget(self.status_bar)

        self.setLayout(main_layout)

    def _create_task_management_tab(self) -> QWidget:
        """创建任务管理标签页"""
        tab = QWidget()
        layout = QHBoxLayout()

        # 左侧：任务控制面板
        left_panel = self._create_task_control_panel()
        layout.addWidget(left_panel, 1)

        # 右侧：任务队列和当前任务
        right_panel = self._create_task_queue_panel()
        layout.addWidget(right_panel, 2)

        tab.setLayout(layout)
        return tab

    def _create_task_control_panel(self) -> QGroupBox:
        """创建任务控制面板"""
        group = QGroupBox("任务控制")
        layout = QVBoxLayout()

        # 任务类型选择
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("任务类型:"))
        self.task_type_combo = QComboBox()
        self.task_type_combo.addItems([t.value for t in TaskType])
        type_layout.addWidget(self.task_type_combo)
        layout.addLayout(type_layout)

        # 任务名称
        self.task_name_edit = QLineEdit()
        self.task_name_edit.setPlaceholderText("输入任务名称...")
        layout.addWidget(QLabel("任务名称:"))
        layout.addWidget(self.task_name_edit)

        # 执行时间
        duration_layout = QHBoxLayout()
        duration_layout.addWidget(QLabel("执行时间(秒):"))
        self.duration_spinbox = QSpinBox()
        self.duration_spinbox.setRange(1, 60)
        self.duration_spinbox.setValue(5)
        duration_layout.addWidget(self.duration_spinbox)
        layout.addLayout(duration_layout)

        # 添加任务按钮
        self.add_task_button = QPushButton("➕ 添加任务")
        self.add_task_button.clicked.connect(self._add_task)
        layout.addWidget(self.add_task_button)

        layout.addStretch()

        # 任务控制按钮
        control_group = QGroupBox("当前任务控制")
        control_layout = QVBoxLayout()

        self.start_button = QPushButton("▶️ 开始任务")
        self.start_button.clicked.connect(self._start_task)
        control_layout.addWidget(self.start_button)

        self.pause_button = QPushButton("⏸️ 暂停任务")
        self.pause_button.clicked.connect(self._pause_task)
        self.pause_button.setEnabled(False)
        control_layout.addWidget(self.pause_button)

        self.resume_button = QPushButton("▶️ 恢复任务")
        self.resume_button.clicked.connect(self._resume_task)
        self.resume_button.setEnabled(False)
        control_layout.addWidget(self.resume_button)

        self.stop_button = QPushButton("⏹️ 停止任务")
        self.stop_button.clicked.connect(self._stop_task)
        self.stop_button.setEnabled(False)
        control_layout.addWidget(self.stop_button)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        group.setLayout(layout)
        return group

    def _create_task_queue_panel(self) -> QWidget:
        """创建任务队列面板"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 当前任务
        current_group = QGroupBox("当前任务")
        current_layout = QVBoxLayout()

        self.current_task_label = QLabel("无任务执行")
        self.current_progress_bar = QProgressBar()
        self.current_progress_bar.setRange(0, 100)

        current_layout.addWidget(self.current_task_label)
        current_layout.addWidget(QLabel("进度:"))
        current_layout.addWidget(self.current_progress_bar)
        current_group.setLayout(current_layout)
        layout.addWidget(current_group)

        # 任务队列
        queue_group = QGroupBox("任务队列")
        queue_layout = QVBoxLayout()

        self.queue_table = QTableWidget()
        self.queue_table.setColumnCount(4)
        self.queue_table.setHorizontalHeaderLabels(["任务ID", "名称", "类型", "状态"])
        self.queue_table.horizontalHeader().setStretchLastSection(True)

        queue_layout.addWidget(self.queue_table)
        queue_group.setLayout(queue_layout)
        layout.addWidget(queue_group)

        widget.setLayout(layout)
        return widget

    def _create_monitoring_tab(self) -> QWidget:
        """创建实时监控标签页"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 系统状态
        status_group = QGroupBox("系统状态")
        status_layout = QHBoxLayout()

        self.worker_status_label = QLabel("工作线程: 空闲")
        self.queue_count_label = QLabel("队列任务: 0")
        self.completed_count_label = QLabel("已完成: 0")
        self.failed_count_label = QLabel("失败: 0")

        status_layout.addWidget(self.worker_status_label)
        status_layout.addWidget(self.queue_count_label)
        status_layout.addWidget(self.completed_count_label)
        status_layout.addWidget(self.failed_count_label)
        status_layout.addStretch()

        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        # 实时图表区域（可扩展）
        chart_group = QGroupBox("性能图表")
        chart_layout = QVBoxLayout()
        chart_layout.addWidget(QLabel("📊 性能监控图表（可扩展）"))
        chart_group.setLayout(chart_layout)
        layout.addWidget(chart_group)

        layout.addStretch()
        widget.setLayout(layout)
        return widget

    def _create_log_tab(self) -> QWidget:
        """创建日志查看标签页"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 日志级别过滤
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("日志级别:"))

        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["全部", "信息", "成功", "警告", "错误"])
        filter_layout.addWidget(self.log_level_combo)

        self.clear_log_button = QPushButton("清空日志")
        self.clear_log_button.clicked.connect(self._clear_log)
        filter_layout.addWidget(self.clear_log_button)
        filter_layout.addStretch()

        layout.addLayout(filter_layout)

        # 日志显示区域
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9))
        layout.addWidget(self.log_text)

        widget.setLayout(layout)
        return widget

    def _create_statistics_tab(self) -> QWidget:
        """创建统计分析标签页"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 统计信息
        stats_group = QGroupBox("统计信息")
        stats_layout = QVBoxLayout()

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)

        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # 操作按钮
        button_layout = QHBoxLayout()

        self.refresh_stats_button = QPushButton("🔄 刷新统计")
        self.refresh_stats_button.clicked.connect(self._refresh_statistics)
        button_layout.addWidget(self.refresh_stats_button)

        self.export_stats_button = QPushButton("📤 导出报告")
        self.export_stats_button.clicked.connect(self._export_statistics)
        button_layout.addWidget(self.export_stats_button)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        widget.setLayout(layout)
        return widget

    def _setup_menu(self):
        """设置菜单栏"""
        menubar = QMenuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件")

        export_action = QAction("导出日志", self)
        export_action.triggered.connect(self._export_logs)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # 工具菜单
        tools_menu = menubar.addMenu("工具")

        clear_all_action = QAction("清空所有数据", self)
        clear_all_action.triggered.connect(self._clear_all_data)
        tools_menu.addAction(clear_all_action)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")

        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

        self.layout().setMenuBar(menubar)

    def _setup_connections(self):
        """建立信号槽连接"""
        # 任务管理器信号
        self.task_manager.task_queue_updated.connect(self._update_queue_display)
        self.task_manager.worker_status_changed.connect(self._update_worker_status)

        # 工作线程信号
        self.task_manager._worker.task_started.connect(self._on_task_started)
        self.task_manager._worker.task_progress.connect(self._on_task_progress)
        self.task_manager._worker.task_completed.connect(self._on_task_completed)
        self.task_manager._worker.task_failed.connect(self._on_task_failed)
        self.task_manager._worker.task_cancelled.connect(self._on_task_cancelled)
        self.task_manager._worker.task_paused.connect(self._on_task_paused)
        self.task_manager._worker.task_resumed.connect(self._on_task_resumed)
        self.task_manager._worker.log_message.connect(self._add_log_message)

    # 任务控制方法
    def _add_task(self):
        """添加新任务"""
        task_type_name = self.task_type_combo.currentText()
        task_name = self.task_name_edit.text().strip()
        duration = self.duration_spinbox.value()

        if not task_name:
            QMessageBox.warning(self, "警告", "请输入任务名称")
            return

        # 查找对应的任务类型
        task_type = None
        for t in TaskType:
            if t.value == task_type_name:
                task_type = t
                break

        if task_type is None:
            QMessageBox.warning(self, "错误", "无效的任务类型")
            return

        # 添加任务
        task_id = self.task_manager.add_task(task_type, task_name, duration)
        self._add_log_message("信息", f"已添加任务到队列: {task_name} ({task_id})")

        # 清空输入
        self.task_name_edit.clear()

        # 自动开始任务
        if not self.task_manager._worker._is_running:
            self._start_task()

    def _start_task(self):
        """开始下一个任务"""
        if self.task_manager.start_next_task():
            self.start_button.setEnabled(False)
            self.pause_button.setEnabled(True)
            self.stop_button.setEnabled(True)
        else:
            self._add_log_message("警告", "没有可执行的任务")

    def _pause_task(self):
        """暂停当前任务"""
        self.task_manager.pause_current_task()
        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(True)

    def _resume_task(self):
        """恢复当前任务"""
        self.task_manager.resume_current_task()
        self.pause_button.setEnabled(True)
        self.resume_button.setEnabled(False)

    def _stop_task(self):
        """停止当前任务"""
        self.task_manager.stop_current_task()

    # 信号处理方法
    def _on_task_started(self, task_id: str):
        self.current_task_label.setText(f"正在执行: {task_id}")
        self.current_progress_bar.setValue(0)
        self._add_log_message("信息", f"任务开始: {task_id}")

    def _on_task_progress(self, task_id: str, progress: int):
        self.current_progress_bar.setValue(progress)

    def _on_task_completed(self, task_id: str, result: str):
        self.current_task_label.setText("任务完成")
        self.current_progress_bar.setValue(100)
        self._add_log_message("成功", f"任务完成: {result}")

        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.stop_button.setEnabled(False)

    def _on_task_failed(self, task_id: str, error: str):
        self.current_task_label.setText(f"任务失败: {error}")
        self._add_log_message("错误", f"任务失败: {error}")

        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.stop_button.setEnabled(False)

    def _on_task_cancelled(self, task_id: str):
        self.current_task_label.setText("任务已取消")
        self._add_log_message("信息", f"任务已取消: {task_id}")

        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.stop_button.setEnabled(False)

    def _on_task_paused(self, task_id: str):
        self.current_task_label.setText(f"任务已暂停: {task_id}")

    def _on_task_resumed(self, task_id: str):
        self.current_task_label.setText(f"任务已恢复: {task_id}")

    # UI更新方法
    def _update_queue_display(self, queue_size: int):
        """更新队列显示"""
        self.queue_count_label.setText(f"队列任务: {queue_size}")

        # 更新队列表格
        queue = self.task_manager.get_task_queue()
        self.queue_table.setRowCount(len(queue))

        for row, task in enumerate(queue):
            self.queue_table.setItem(row, 0, QTableWidgetItem(task.task_id))
            self.queue_table.setItem(row, 1, QTableWidgetItem(task.name))
            self.queue_table.setItem(row, 2, QTableWidgetItem(task.task_type.value))
            self.queue_table.setItem(row, 3, QTableWidgetItem(task.status.value))

    def _update_worker_status(self, is_running: bool):
        """更新工作线程状态"""
        if is_running:
            self.worker_status_label.setText("工作线程: 忙碌")
        else:
            self.worker_status_label.setText("工作线程: 空闲")

    def _update_status(self):
        """定时更新状态"""
        stats = self.task_manager.get_worker_statistics()
        self.completed_count_label.setText(f"已完成: {stats['tasks_completed']}")
        self.failed_count_label.setText(f"失败: {stats['tasks_failed']}")

    # 日志相关方法
    def _add_log_message(self, level: str, message: str):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")

        # 根据级别设置颜色
        color_map = {
            "信息": "black",
            "成功": "green",
            "警告": "orange",
            "错误": "red",
            "进度": "blue"
        }

        color = color_map.get(level, "black")

        # 添加到日志显示
        self.log_text.append(f'<span style="color: {color}">[{timestamp}] [{level}] {message}</span>')

        # 自动滚动到底部
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.log_text.setTextCursor(cursor)

    def _clear_log(self):
        """清空日志"""
        self.log_text.clear()

    # 统计相关方法
    def _refresh_statistics(self):
        """刷新统计信息"""
        stats = self.task_manager.get_worker_statistics()

        stats_text = f"""
系统统计信息
============

任务执行统计:
- 已完成任务: {stats['tasks_completed']}
- 失败任务: {stats['tasks_failed']}
- 成功率: {self._calculate_success_rate():.1f}%

当前状态:
- 工作线程状态: {'忙碌' if stats['is_running'] else '空闲'}
- 是否暂停: {'是' if stats['is_paused'] else '否'}

队列信息:
- 待执行任务: {len(self.task_manager.get_task_queue())}

历史记录:
- 总处理任务数: {len(self.task_history)}
        """

        self.stats_text.setText(stats_text)

    def _calculate_success_rate(self) -> float:
        """计算成功率"""
        stats = self.task_manager.get_worker_statistics()
        total = stats['tasks_completed'] + stats['tasks_failed']
        if total == 0:
            return 0.0
        return (stats['tasks_completed'] / total) * 100

    def _export_statistics(self):
        """导出统计报告"""
        filename = f"statistics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.stats_text.toPlainText())
            self._add_log_message("成功", f"统计报告已导出: {filename}")
        except Exception as e:
            self._add_log_message("错误", f"导出失败: {str(e)}")

    # 其他功能方法
    def _export_logs(self):
        """导出日志"""
        filename = f"system_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"<html><head><title>系统日志</title></head><body>")
                f.write(f"<h1>系统日志 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</h1>")
                f.write(self.log_text.toHtml())
                f.write(f"</body></html>")
            self._add_log_message("成功", f"日志已导出: {filename}")
        except Exception as e:
            self._add_log_message("错误", f"导出失败: {str(e)}")

    def _clear_all_data(self):
        """清空所有数据"""
        reply = QMessageBox.question(self, "确认", "确定要清空所有数据吗？",
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.task_history.clear()
            self._clear_log()
            self._refresh_statistics()
            self._add_log_message("信息", "所有数据已清空")

    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于",
                         "企业级多线程任务管理系统\n\n"
                         "版本: 1.0\n"
                         "作者: PyQt教学团队\n\n"
                         "这是一个完整的企业级多线程应用示例，\n"
                         "展示了专业级的任务管理和线程控制功能。")

    def closeEvent(self, event):
        """窗口关闭事件"""
        # 清理资源
        self.task_manager.cleanup()
        event.accept()


# ===== 程序入口 =====
if __name__ == "__main__":
    print("🚀 启动企业级多线程任务管理系统")
    print("=" * 70)
    print("📚 系统特性：")
    print("   🎯 完整的任务生命周期管理")
    print("   🔄 暂停/恢复/停止功能")
    print("   🛡️ 错误处理和异常恢复")
    print("   📊 实时监控和统计分析")
    print("   📝 详细的日志记录系统")
    print("   🎨 专业的用户界面")
    print("")
    print("💡 使用说明：")
    print("   1. 在'任务管理'标签页添加新任务")
    print("   2. 使用控制按钮管理任务执行")
    print("   3. 在'实时监控'标签页查看系统状态")
    print("   4. 在'日志查看'标签页查看详细日志")
    print("   5. 在'统计分析'标签页查看执行统计")
    print("=" * 70)

    app = QApplication(sys.argv)
    window = EnterpriseMainWindow()
    window.show()

    print("✅ 系统启动成功！")
    print("🎯 欢迎使用企业级多线程任务管理系统！")
    print("=" * 70)

    exit_code = app.exec_()

    print(f"\n🚪 系统关闭，退出代码：{exit_code}")
    print("🎓 学习总结：")
    print("   ✅ 你已经掌握了企业级多线程应用开发！")
    print("   ✅ 理解了完整的任务管理架构")
    print("   ✅ 学会了复杂的线程间通信机制")
    print("   ✅ 掌握了错误处理和资源管理")
    print("   📈 这为开发生产级应用奠定了坚实基础！")

    sys.exit(exit_code)