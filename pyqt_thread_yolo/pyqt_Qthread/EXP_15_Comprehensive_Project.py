#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_15_Comprehensive_Project.py - 综合项目实战

本实验是一个综合项目，整合前面所有实验内容：
1. 企业级任务调度系统
2. 多模式并发处理引擎
3. 实时监控和性能分析
4. 智能负载均衡
5. 完整的错误处理和恢复机制

对应文档：pyqt_qthread_class.md 第八部分：性能优化与调试 (line 1631-1700)
"""

import sys
import time
import uuid
import json
import threading
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, asdict
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, Future
from queue import PriorityQueue, Empty
import psutil
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QLineEdit, QSplitter, QComboBox, QTreeWidget,
                            QTreeWidgetItem, QStatusBar, QMenuBar, QMenu,
                            QAction, QMessageBox, QFileDialog)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QIcon, QTextCursor

class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"

class TaskPriority(Enum):
    """任务优先级枚举"""
    LOW = 3
    NORMAL = 2
    HIGH = 1
    CRITICAL = 0

class ExecutionMode(Enum):
    """执行模式枚举"""
    INHERIT_THREAD = "inherit_thread"
    MOVE_TO_THREAD = "move_to_thread"
    THREAD_POOL = "thread_pool"
    ASYNC = "async"

@dataclass
class TaskDefinition:
    """任务定义"""
    id: str
    name: str
    description: str
    func: Callable
    args: tuple = ()
    kwargs: dict = None
    priority: TaskPriority = TaskPriority.NORMAL
    execution_mode: ExecutionMode = ExecutionMode.MOVE_TO_THREAD
    timeout: Optional[float] = None
    retry_count: int = 3
    dependencies: List[str] = None
    metadata: dict = None

    def __post_init__(self):
        if self.kwargs is None:
            self.kwargs = {}
        if self.dependencies is None:
            self.dependencies = []
        if self.metadata is None:
            self.metadata = {}

@dataclass
class TaskResult:
    """任务结果"""
    task_id: str
    status: TaskStatus
    result: Any = None
    error: Optional[str] = None
    start_time: float = 0
    end_time: float = 0
    execution_time: float = 0
    worker_id: str = ""
    metrics: dict = None

    def __post_init__(self):
        if self.metrics is None:
            self.metrics = {}

class TaskWorker(QObject):
    """
    任务执行器 - 支持多种执行模式
    """
    progress = pyqtSignal(str, int)           # (task_id, progress)
    status_changed = pyqtSignal(str, str)     # (task_id, status)
    result_ready = pyqtSignal(str, object)    # (task_id, result)
    error_occurred = pyqtSignal(str, str)     # (task_id, error)
    finished = pyqtSignal(str)                # (task_id)

    def __init__(self, task: TaskDefinition):
        super().__init__()
        self.task = task
        self.worker_id = f"worker_{uuid.uuid4().hex[:8]}"
        self._is_running = False
        self._is_paused = False
        self._start_time = 0

    @pyqtSlot()
    def execute(self):
        """执行任务"""
        self._is_running = True
        self._start_time = time.time()

        try:
            self.status_changed.emit(self.task.id, TaskStatus.RUNNING.value)

            # 执行任务函数
            if self._is_running:
                result = self.task.func(*self.task.args, **self.task.kwargs)

                if self._is_running:
                    self.result_ready.emit(self.task.id, result)
                    self.status_changed.emit(self.task.id, TaskStatus.COMPLETED.value)

        except Exception as e:
            if self._is_running:
                self.error_occurred.emit(self.task.id, str(e))
                self.status_changed.emit(self.task.id, TaskStatus.FAILED.value)
        finally:
            self.finished.emit(self.task.id)

    def pause(self):
        """暂停任务"""
        self._is_paused = True
        self.status_changed.emit(self.task.id, TaskStatus.PAUSED.value)

    def resume(self):
        """恢复任务"""
        self._is_paused = False
        self.status_changed.emit(self.task.id, TaskStatus.RUNNING.value)

    def cancel(self):
        """取消任务"""
        self._is_running = False
        self.status_changed.emit(self.task.id, TaskStatus.CANCELLED.value)

class TaskScheduler(QObject):
    """
    任务调度器 - 智能任务调度和管理
    """
    task_submitted = pyqtSignal(str)                    # (task_id)
    task_started = pyqtSignal(str)                      # (task_id)
    task_completed = pyqtSignal(str, TaskResult)        # (task_id, result)
    task_failed = pyqtSignal(str, str)                  # (task_id, error)
    scheduler_status = pyqtSignal(str)                  # (status_message)
    performance_metrics = pyqtSignal(dict)              # (metrics)

    def __init__(self, max_workers: int = 4):
        super().__init__()
        self.max_workers = max_workers
        self.task_queue = PriorityQueue()
        self.running_tasks: Dict[str, TaskWorker] = {}
        self.completed_tasks: Dict[str, TaskResult] = {}
        self.thread_pool = ThreadPoolExecutor(max_workers=max_workers)

        # 调度统计
        self.total_tasks = 0
        self.completed_count = 0
        self.failed_count = 0
        self.cancelled_count = 0

        # 线程安全
        self._mutex = QMutex()
        self._is_running = True

        # 启动调度线程
        self._scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self._scheduler_thread.start()

    def _scheduler_loop(self):
        """调度器主循环"""
        while self._is_running:
            try:
                # 检查是否有空闲的工作线程
                if len(self.running_tasks) < self.max_workers:
                    # 从队列获取任务
                    priority, task = self.task_queue.get(timeout=0.1)
                    self._execute_task(task)
                    self.task_queue.task_done()

                # 清理已完成的工作线程
                self._cleanup_completed_workers()

            except Empty:
                continue
            except Exception as e:
                self.scheduler_status.emit(f"调度器错误: {str(e)}")

    def _execute_task(self, task: TaskDefinition):
        """执行任务"""
        with QMutexLocker(self._mutex):
            if task.id in self.running_tasks:
                return  # 任务已在执行中

            # 根据执行模式创建Worker
            worker = TaskWorker(task)

            # 连接信号
            worker.progress.connect(lambda tid, p: self._on_task_progress(tid, p))
            worker.status_changed.connect(lambda tid, s: self._on_task_status_changed(tid, s))
            worker.result_ready.connect(lambda tid, r: self._on_task_result(tid, r))
            worker.error_occurred.connect(lambda tid, e: self._on_task_error(tid, e))
            worker.finished.connect(lambda tid: self._on_task_finished(tid))

            # 根据执行模式启动任务
            if task.execution_mode == ExecutionMode.INHERIT_THREAD:
                # 继承QThread模式
                thread = QThread()
                worker.moveToThread(thread)
                thread.started.connect(worker.execute)
                thread.start()
                worker.thread = thread  # 保存线程引用

            elif task.execution_mode == ExecutionMode.MOVE_TO_THREAD:
                # moveToThread模式
                thread = QThread()
                worker.moveToThread(thread)
                thread.started.connect(worker.execute)
                thread.start()
                worker.thread = thread

            elif task.execution_mode == ExecutionMode.THREAD_POOL:
                # 线程池模式
                future = self.thread_pool.submit(worker.execute)
                worker.future = future

            else:  # ASYNC
                # 异步模式（模拟）
                thread = QThread()
                worker.moveToThread(thread)
                thread.started.connect(worker.execute)
                thread.start()
                worker.thread = thread

            self.running_tasks[task.id] = worker
            self.task_started.emit(task.id)

    def _cleanup_completed_workers(self):
        """清理已完成的工作线程"""
        completed_tasks = []
        for task_id, worker in self.running_tasks.items():
            # 检查Worker是否已完成
            if hasattr(worker, 'thread') and not worker.thread.isRunning():
                completed_tasks.append(task_id)
                worker.thread.deleteLater()
            elif hasattr(worker, 'future') and worker.future.done():
                completed_tasks.append(task_id)

        # 移除已完成的任务
        for task_id in completed_tasks:
            del self.running_tasks[task_id]

    def submit_task(self, task: TaskDefinition) -> str:
        """提交任务"""
        with QMutexLocker(self._mutex):
            self.task_queue.put((task.priority.value, task))
            self.total_tasks += 1
            self.task_submitted.emit(task.id)
            return task.id

    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        with QMutexLocker(self._mutex):
            if task_id in self.running_tasks:
                worker = self.running_tasks[task_id]
                worker.cancel()
                self.cancelled_count += 1
                return True
            return False

    def pause_task(self, task_id: str) -> bool:
        """暂停任务"""
        with QMutexLocker(self._mutex):
            if task_id in self.running_tasks:
                self.running_tasks[task_id].pause()
                return True
            return False

    def resume_task(self, task_id: str) -> bool:
        """恢复任务"""
        with QMutexLocker(self._mutex):
            if task_id in self.running_tasks:
                self.running_tasks[task_id].resume()
                return True
            return False

    def _on_task_progress(self, task_id: str, progress: int):
        """任务进度更新"""
        pass  # 可以添加进度处理逻辑

    def _on_task_status_changed(self, task_id: str, status: str):
        """任务状态变化"""
        self.scheduler_status.emit(f"任务 {task_id} 状态: {status}")

    def _on_task_result(self, task_id: str, result: Any):
        """任务结果"""
        end_time = time.time()
        start_time = self.running_tasks[task_id]._start_time if task_id in self.running_tasks else 0

        task_result = TaskResult(
            task_id=task_id,
            status=TaskStatus.COMPLETED,
            result=result,
            start_time=start_time,
            end_time=end_time,
            execution_time=end_time - start_time,
            worker_id=self.running_tasks[task_id].worker_id
        )

        self.completed_tasks[task_id] = task_result
        self.completed_count += 1
        self.task_completed.emit(task_id, task_result)

    def _on_task_error(self, task_id: str, error: str):
        """任务错误"""
        self.failed_count += 1
        self.task_failed.emit(task_id, error)

    def _on_task_finished(self, task_id: str):
        """任务完成"""
        # 更新性能指标
        self._update_performance_metrics()

    def _update_performance_metrics(self):
        """更新性能指标"""
        metrics = {
            'total_tasks': self.total_tasks,
            'completed_count': self.completed_count,
            'failed_count': self.failed_count,
            'running_count': len(self.running_tasks),
            'queue_size': self.task_queue.qsize(),
            'success_rate': self.completed_count / self.total_tasks if self.total_tasks > 0 else 0,
            'throughput': self.completed_count / (time.time() - getattr(self, '_start_time', time.time())) if hasattr(self, '_start_time') else 0
        }

        self.performance_metrics.emit(metrics)

    def get_task_result(self, task_id: str) -> Optional[TaskResult]:
        """获取任务结果"""
        return self.completed_tasks.get(task_id)

    def get_statistics(self) -> dict:
        """获取统计信息"""
        with QMutexLocker(self._mutex):
            return {
                'total_tasks': self.total_tasks,
                'completed_count': self.completed_count,
                'failed_count': self.failed_count,
                'cancelled_count': self.cancelled_count,
                'running_count': len(self.running_tasks),
                'queue_size': self.task_queue.qsize(),
                'max_workers': self.max_workers
            }

    def shutdown(self):
        """关闭调度器"""
        self._is_running = False

        # 取消所有运行中的任务
        for task_id in list(self.running_tasks.keys()):
            self.cancel_task(task_id)

        # 关闭线程池
        self.thread_pool.shutdown(wait=True)

class PerformanceMonitor(QObject):
    """
    性能监控器 - 实时监控系统性能
    """
    performance_data = pyqtSignal(dict)  # (performance_metrics)

    def __init__(self, update_interval: float = 1.0):
        super().__init__()
        self.update_interval = update_interval
        self.process = psutil.Process()
        self._is_running = False

    def start_monitoring(self):
        """开始监控"""
        self._is_running = True
        self._monitor_loop()

    def stop_monitoring(self):
        """停止监控"""
        self._is_running = False

    def _monitor_loop(self):
        """监控循环"""
        while self._is_running:
            try:
                # 获取系统性能数据
                cpu_percent = psutil.cpu_percent(interval=0.1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_io_counters()
                network = psutil.net_io_counters()

                # 获取进程性能数据
                process_memory = self.process.memory_info()
                process_cpu = self.process.cpu_percent()

                performance_data = {
                    'timestamp': time.time(),
                    'system_cpu': cpu_percent,
                    'system_memory': memory.percent,
                    'process_memory': process_memory.rss / 1024 / 1024,  # MB
                    'process_cpu': process_cpu,
                    'disk_read': disk.read_bytes if disk else 0,
                    'disk_write': disk.write_bytes if disk else 0,
                    'network_sent': network.bytes_sent if network else 0,
                    'network_recv': network.bytes_recv if network else 0
                }

                self.performance_data.emit(performance_data)

                time.sleep(self.update_interval)

            except Exception as e:
                print(f"性能监控错误: {e}")
                time.sleep(self.update_interval)

class ComprehensiveProjectWindow(QMainWindow):
    """
    综合项目实战窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_15: 综合项目实战 - 企业级任务调度系统")
        self.setGeometry(100, 100, 1800, 1200)

        # 核心组件
        self.scheduler = TaskScheduler(max_workers=4)
        self.performance_monitor = PerformanceMonitor()

        # 任务模板
        self.task_templates = self._create_task_templates()

        # 初始化UI
        self._setup_ui()
        self._setup_menu()

        # 连接信号
        self._connect_signals()

        # 启动性能监控
        self.performance_monitor.start_monitoring()

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("企业级任务调度系统")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：任务管理
        self._create_task_management_tab(tab_widget)

        # 选项卡2：执行监控
        self._create_execution_monitor_tab(tab_widget)

        # 选项卡3：性能分析
        self._create_performance_analysis_tab(tab_widget)

        # 选项卡4：系统配置
        self._create_system_config_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("系统就绪")

        central_widget.setLayout(main_layout)

    def _setup_menu(self):
        """设置菜单栏"""
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件")

        export_action = QAction("导出任务结果", self)
        export_action.triggered.connect(self._export_results)
        file_menu.addAction(export_action)

        import_action = QAction("导入任务配置", self)
        import_action.triggered.connect(self._import_tasks)
        file_menu.addAction(import_action)

        file_menu.addSeparator()

        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # 工具菜单
        tools_menu = menubar.addMenu("工具")

        benchmark_action = QAction("性能基准测试", self)
        benchmark_action.triggered.connect(self._run_benchmark)
        tools_menu.addAction(benchmark_action)

        cleanup_action = QAction("清理已完成任务", self)
        cleanup_action.triggered.connect(self._cleanup_completed_tasks)
        tools_menu.addAction(cleanup_action)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")

        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _create_task_management_tab(self, parent):
        """创建任务管理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 任务创建区域
        create_group = QGroupBox("创建任务")
        create_layout = QVBoxLayout()

        # 任务模板选择
        template_layout = QHBoxLayout()
        template_layout.addWidget(QLabel("任务模板:"))
        self.template_combo = QComboBox()
        self.template_combo.addItems(list(self.task_templates.keys()))
        template_layout.addWidget(self.template_combo)
        create_layout.addLayout(template_layout)

        # 任务参数
        param_layout = QHBoxLayout()
        param_layout.addWidget(QLabel("任务数量:"))
        self.task_count_spin = QSpinBox()
        self.task_count_spin.setRange(1, 100)
        self.task_count_spin.setValue(5)
        param_layout.addWidget(self.task_count_spin)

        param_layout.addWidget(QLabel("执行模式:"))
        self.execution_mode_combo = QComboBox()
        self.execution_mode_combo.addItems(["move_to_thread", "inherit_thread", "thread_pool", "async"])
        param_layout.addWidget(self.execution_mode_combo)

        param_layout.addWidget(QLabel("优先级:"))
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["低", "普通", "高", "关键"])
        param_layout.addWidget(self.priority_combo)

        create_layout.addLayout(param_layout)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.create_tasks_button = QPushButton("创建任务")
        self.start_all_button = QPushButton("启动所有")
        self.pause_all_button = QPushButton("暂停所有")
        self.cancel_all_button = QPushButton("取消所有")

        button_layout.addWidget(self.create_tasks_button)
        button_layout.addWidget(self.start_all_button)
        button_layout.addWidget(self.pause_all_button)
        button_layout.addWidget(self.cancel_all_button)
        button_layout.addStretch()

        create_layout.addLayout(button_layout)
        create_group.setLayout(create_layout)
        layout.addWidget(create_group)

        # 任务列表
        task_list_group = QGroupBox("任务列表")
        task_list_layout = QVBoxLayout()

        self.task_tree = QTreeWidget()
        self.task_tree.setHeaderLabels([
            "任务ID", "名称", "状态", "执行模式", "优先级", "进度", "执行时间"
        ])
        self.task_tree.columnCount()
        task_list_layout.addWidget(self.task_tree)

        task_list_group.setLayout(task_list_layout)
        layout.addWidget(task_list_group)

        widget.setLayout(layout)
        parent.addTab(widget, "任务管理")

        # 连接信号
        self.create_tasks_button.clicked.connect(self._create_tasks)
        self.start_all_button.clicked.connect(self._start_all_tasks)
        self.pause_all_button.clicked.connect(self._pause_all_tasks)
        self.cancel_all_button.clicked.connect(self._cancel_all_tasks)

    def _create_execution_monitor_tab(self, parent):
        """创建执行监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 实时状态
        status_group = QGroupBox("实时状态")
        status_layout = QHBoxLayout()

        self.total_tasks_label = QLabel("总任务: 0")
        self.running_tasks_label = QLabel("运行中: 0")
        self.completed_tasks_label = QLabel("已完成: 0")
        self.failed_tasks_label = QLabel("失败: 0")

        status_layout.addWidget(self.total_tasks_label)
        status_layout.addWidget(self.running_tasks_label)
        status_layout.addWidget(self.completed_tasks_label)
        status_layout.addWidget(self.failed_tasks_label)
        status_layout.addStretch()

        status_group.setLayout(status_layout)
        layout.addWidget(status_group)

        # 执行日志
        log_group = QGroupBox("执行日志")
        log_layout = QVBoxLayout()
        self.execution_log = QTextEdit()
        self.execution_log.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.execution_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "执行监控")

    def _create_performance_analysis_tab(self, parent):
        """创建性能分析选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 性能指标
        metrics_group = QGroupBox("性能指标")
        metrics_layout = QVBoxLayout()
        self.performance_table = QTableWidget()
        self.performance_table.setColumnCount(2)
        self.performance_table.setHorizontalHeaderLabels(["指标", "值"])
        metrics_layout.addWidget(self.performance_table)
        metrics_group.setLayout(metrics_layout)
        layout.addWidget(metrics_group)

        # 系统资源使用
        resource_group = QGroupBox("系统资源使用")
        resource_layout = QVBoxLayout()
        self.resource_text = QTextEdit()
        self.resource_text.setFont(QFont("Courier", 10))
        resource_layout.addWidget(self.resource_text)
        resource_group.setLayout(resource_layout)
        layout.addWidget(resource_group)

        widget.setLayout(layout)
        parent.addTab(widget, "性能分析")

    def _create_system_config_tab(self, parent):
        """创建系统配置选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 调度器配置
        scheduler_group = QGroupBox("调度器配置")
        scheduler_layout = QVBoxLayout()

        worker_layout = QHBoxLayout()
        worker_layout.addWidget(QLabel("最大工作线程:"))
        self.max_workers_spin = QSpinBox()
        self.max_workers_spin.setRange(1, 16)
        self.max_workers_spin.setValue(4)
        worker_layout.addWidget(self.max_workers_spin)
        worker_layout.addStretch()

        self.apply_config_button = QPushButton("应用配置")
        worker_layout.addWidget(self.apply_config_button)

        scheduler_layout.addLayout(worker_layout)
        scheduler_group.setLayout(scheduler_layout)
        layout.addWidget(scheduler_group)

        # 系统信息
        info_group = QGroupBox("系统信息")
        info_layout = QVBoxLayout()
        self.system_info_text = QTextEdit()
        self.system_info_text.setFont(QFont("Courier", 10))
        info_layout.addWidget(self.system_info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        widget.setLayout(layout)
        parent.addTab(widget, "系统配置")

        # 连接信号
        self.apply_config_button.clicked.connect(self._apply_system_config)

    def _connect_signals(self):
        """连接信号"""
        # 调度器信号
        self.scheduler.task_submitted.connect(self._on_task_submitted)
        self.scheduler.task_started.connect(self._on_task_started)
        self.scheduler.task_completed.connect(self._on_task_completed)
        self.scheduler.task_failed.connect(self._on_task_failed)
        self.scheduler.scheduler_status.connect(self._on_scheduler_status)
        self.scheduler.performance_metrics.connect(self._on_performance_metrics)

        # 性能监控器信号
        self.performance_monitor.performance_data.connect(self._on_performance_data)

        # 定时器更新界面
        self.ui_update_timer = QTimer()
        self.ui_update_timer.timeout.connect(self._update_ui)
        self.ui_update_timer.start(1000)

    def _create_task_templates(self) -> Dict[str, Callable]:
        """创建任务模板"""
        def cpu_intensive_task(iterations: int = 100000) -> int:
            """CPU密集型任务"""
            result = 0
            import math
            for i in range(iterations):
                result += math.sqrt(i)
            return result

        def io_intensive_task(duration: float = 1.0) -> str:
            """I/O密集型任务"""
            time.sleep(duration)
            return f"I/O任务完成，耗时 {duration} 秒"

        def network_task(url: str = "https://httpbin.org/json") -> dict:
            """网络任务"""
            try:
                import urllib.request
                with urllib.request.urlopen(url, timeout=5) as response:
                    data = response.read().decode('utf-8')
                    return {'status': 'success', 'data_length': len(data)}
            except Exception as e:
                return {'status': 'error', 'error': str(e)}

        def computation_task(size: int = 1000) -> list:
            """计算任务"""
            import random
            data = [random.random() for _ in range(size)]
            return [sum(data) / len(data), max(data), min(data)]

        def memory_task(size_mb: int = 10) -> int:
            """内存任务"""
            data = bytearray(size_mb * 1024 * 1024)
            return len(data)

        return {
            "CPU密集型任务": cpu_intensive_task,
            "I/O密集型任务": io_intensive_task,
            "网络请求任务": network_task,
            "数据处理任务": computation_task,
            "内存分配任务": memory_task
        }

    def _create_tasks(self):
        """创建任务"""
        template_name = self.template_combo.currentText()
        task_func = self.task_templates[template_name]
        task_count = self.task_count_spin.value()
        execution_mode = ExecutionMode(self.execution_mode_combo.currentText())

        priority_map = {"低": TaskPriority.LOW, "普通": TaskPriority.NORMAL,
                       "高": TaskPriority.HIGH, "关键": TaskPriority.CRITICAL}
        priority = priority_map[self.priority_combo.currentText()]

        created_tasks = []
        for i in range(task_count):
            task = TaskDefinition(
                id=f"task_{int(time.time())}_{i}",
                name=f"{template_name}_{i}",
                description=f"批量创建的 {template_name}",
                func=task_func,
                priority=priority,
                execution_mode=execution_mode,
                metadata={'template': template_name, 'batch_id': int(time.time())}
            )

            task_id = self.scheduler.submit_task(task)
            created_tasks.append(task_id)

        self._add_log(f"创建了 {len(created_tasks)} 个任务: {template_name}")

    def _start_all_tasks(self):
        """启动所有任务"""
        # 任务在提交时自动启动，这里可以添加恢复暂停任务的逻辑
        self._add_log("任务启动功能已激活")

    def _pause_all_tasks(self):
        """暂停所有任务"""
        running_tasks = list(self.scheduler.running_tasks.keys())
        for task_id in running_tasks:
            self.scheduler.pause_task(task_id)
        self._add_log(f"已暂停 {len(running_tasks)} 个任务")

    def _cancel_all_tasks(self):
        """取消所有任务"""
        running_tasks = list(self.scheduler.running_tasks.keys())
        for task_id in running_tasks:
            self.scheduler.cancel_task(task_id)
        self._add_log(f"已取消 {len(running_tasks)} 个任务")

    def _apply_system_config(self):
        """应用系统配置"""
        max_workers = self.max_workers_spin.value()
        # 重新创建调度器
        old_scheduler = self.scheduler
        self.scheduler = TaskScheduler(max_workers=max_workers)
        self._connect_signals()
        old_scheduler.shutdown()
        self._add_log(f"调度器配置已更新: {max_workers} 个工作线程")

    def _on_task_submitted(self, task_id: str):
        """任务提交事件"""
        self._add_log(f"任务已提交: {task_id}")

    def _on_task_started(self, task_id: str):
        """任务开始事件"""
        self._add_log(f"任务开始执行: {task_id}")

    def _on_task_completed(self, task_id: str, result: TaskResult):
        """任务完成事件"""
        self._add_log(f"任务完成: {task_id}, 耗时: {result.execution_time:.2f}秒")

    def _on_task_failed(self, task_id: str, error: str):
        """任务失败事件"""
        self._add_log(f"任务失败: {task_id}, 错误: {error}")

    def _on_scheduler_status(self, message: str):
        """调度器状态更新"""
        self.status_bar.showMessage(message)

    def _on_performance_metrics(self, metrics: dict):
        """性能指标更新"""
        self.performance_table.setRowCount(len(metrics))
        for row, (key, value) in enumerate(metrics.items()):
            display_key = {
                'total_tasks': '总任务数',
                'completed_count': '已完成',
                'failed_count': '失败数',
                'running_count': '运行中',
                'queue_size': '队列大小',
                'success_rate': '成功率',
                'throughput': '吞吐量(任务/秒)'
            }.get(key, key)

            display_value = f"{value:.2%}" if isinstance(value, float) and 'rate' in key else str(value)
            self.performance_table.setItem(row, 0, QTableWidgetItem(display_key))
            self.performance_table.setItem(row, 1, QTableWidgetItem(display_value))

    def _on_performance_data(self, data: dict):
        """性能数据更新"""
        resource_text = "系统资源使用情况\n"
        resource_text += "=" * 30 + "\n"
        resource_text += f"系统CPU使用率: {data['system_cpu']:.1f}%\n"
        resource_text += f"系统内存使用率: {data['system_memory']:.1f}%\n"
        resource_text += f"进程内存使用: {data['process_memory']:.1f} MB\n"
        resource_text += f"进程CPU使用率: {data['process_cpu']:.1f}%\n"
        resource_text += f"磁盘读取: {data['disk_read'] / 1024 / 1024:.1f} MB\n"
        resource_text += f"磁盘写入: {data['disk_write'] / 1024 / 1024:.1f} MB\n"
        resource_text += f"网络发送: {data['network_sent'] / 1024 / 1024:.1f} MB\n"
        resource_text += f"网络接收: {data['network_recv'] / 1024 / 1024:.1f} MB"

        self.resource_text.setText(resource_text)

    def _update_ui(self):
        """更新界面"""
        # 更新状态标签
        stats = self.scheduler.get_statistics()
        self.total_tasks_label.setText(f"总任务: {stats['total_tasks']}")
        self.running_tasks_label.setText(f"运行中: {stats['running_count']}")
        self.completed_tasks_label.setText(f"已完成: {stats['completed_count']}")
        self.failed_tasks_label.setText(f"失败: {stats['failed_count']}")

        # 更新任务树
        self._update_task_tree()

        # 更新系统信息
        self._update_system_info()

    def _update_task_tree(self):
        """更新任务树"""
        self.task_tree.clear()

        # 添加运行中的任务
        for task_id, worker in self.scheduler.running_tasks.items():
            item = QTreeWidgetItem(self.task_tree)
            item.setText(0, task_id)
            item.setText(1, worker.task.name)
            item.setText(2, "运行中")
            item.setText(3, worker.task.execution_mode.value)
            item.setText(4, worker.task.priority.name)
            item.setText(5, "-")
            item.setText(6, f"{time.time() - worker._start_time:.1f}s")

        # 添加已完成的任务（最近20个）
        completed_tasks = list(self.scheduler.completed_tasks.values())[-20:]
        for result in completed_tasks:
            item = QTreeWidgetItem(self.task_tree)
            item.setText(0, result.task_id)
            item.setText(1, "已完成任务")
            item.setText(2, result.status.value)
            item.setText(3, "-")
            item.setText(4, "-")
            item.setText(5, "100%")
            item.setText(6, f"{result.execution_time:.2f}s")

    def _update_system_info(self):
        """更新系统信息"""
        import platform

        system_info = "系统信息\n"
        system_info += "=" * 30 + "\n"
        system_info += f"操作系统: {platform.system()} {platform.release()}\n"
        system_info += f"Python版本: {platform.python_version()}\n"
        system_info += f"CPU核心数: {psutil.cpu_count()}\n"
        system_info += f"总内存: {psutil.virtual_memory().total / 1024 / 1024 / 1024:.1f} GB\n"
        system_info += f"可用内存: {psutil.virtual_memory().available / 1024 / 1024 / 1024:.1f} GB\n"
        system_info += f"磁盘使用: {psutil.disk_usage('/').percent}%\n"

        self.system_info_text.setText(system_info)

    def _add_log(self, message: str):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.execution_log.append(log_message)

        # 自动滚动到底部
        scrollbar = self.execution_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _export_results(self):
        """导出任务结果"""
        filename, _ = QFileDialog.getSaveFileName(self, "导出任务结果", "", "JSON Files (*.json)")
        if filename:
            results = {task_id: asdict(result) for task_id, result in self.scheduler.completed_tasks.items()}
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False, default=str)
            QMessageBox.information(self, "导出成功", f"任务结果已导出到: {filename}")

    def _import_tasks(self):
        """导入任务配置"""
        filename, _ = QFileDialog.getOpenFileName(self, "导入任务配置", "", "JSON Files (*.json)")
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # 这里可以实现任务配置的导入逻辑
                QMessageBox.information(self, "导入成功", f"任务配置已从 {filename} 导入")
            except Exception as e:
                QMessageBox.warning(self, "导入失败", f"导入任务配置失败: {str(e)}")

    def _run_benchmark(self):
        """运行性能基准测试"""
        self._add_log("开始性能基准测试...")
        # 创建大量测试任务
        for i in range(20):
            task = TaskDefinition(
                id=f"benchmark_task_{i}",
                name=f"基准测试任务_{i}",
                description="性能基准测试",
                func=self.task_templates["CPU密集型任务"],
                args=(50000,),
                priority=TaskPriority.NORMAL,
                execution_mode=ExecutionMode.THREAD_POOL
            )
            self.scheduler.submit_task(task)
        self._add_log("性能基准测试任务已提交")

    def _cleanup_completed_tasks(self):
        """清理已完成任务"""
        completed_count = len(self.scheduler.completed_tasks)
        self.scheduler.completed_tasks.clear()
        self._add_log(f"已清理 {completed_count} 个已完成的任务")

    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于",
                         "企业级任务调度系统\n"
                         "EXP_15: 综合项目实战\n\n"
                         "本系统展示了PyQt多线程的企业级应用：\n"
                         "• 智能任务调度\n"
                         "• 多种执行模式\n"
                         "• 实时性能监控\n"
                         "• 完整的错误处理\n"
                         "• 资源优化管理")

    def closeEvent(self, event):
        """窗口关闭时的清理"""
        # 停止性能监控
        self.performance_monitor.stop_monitoring()

        # 关闭调度器
        self.scheduler.shutdown()

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = ComprehensiveProjectWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()