#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第零章示例 6：综合实践 - 多线程任务管理器
完整集成所学知识，实现一个生产级的多线程任务管理系统

这个综合示例将整合前面学到的所有知识：
1. 线程池管理
2. 任务队列和调度
3. 进度监控和状态管理
4. 错误处理和恢复机制
5. 信号槽通信
6. 性能监控和优化

运行这个示例：
python 5_complete_example.py
"""

import sys
import time
import threading
import queue
import random
import uuid
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QTextEdit, QProgressBar,
                            QTabWidget, QGroupBox, QMessageBox, QTableWidget,
                            QTableWidgetItem, QHeaderView, QSpinBox, QComboBox,
                            QCheckBox, QSplitter, QFrame)
from PyQt5.QtCore import (QObject, QThread, pyqtSignal, pyqtSlot, QTimer,
                          Qt, QMutex, QMutexLocker, QWaitCondition)

# 任务状态枚举
class TaskStatus(Enum):
    PENDING = "待处理"
    RUNNING = "运行中"
    COMPLETED = "已完成"
    FAILED = "失败"
    CANCELLED = "已取消"
    TIMEOUT = "超时"

# 任务优先级枚举
class TaskPriority(Enum):
    LOW = 3
    NORMAL = 2
    HIGH = 1
    URGENT = 0

@dataclass
class Task:
    """任务数据类"""
    id: str
    name: str
    func: Callable
    args: tuple = ()
    kwargs: dict = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    max_retries: int = 3
    timeout: float = 30.0
    created_time: float = field(default_factory=time.time)
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[Exception] = None
    retry_count: int = 0
    progress: int = 0

class TaskManagerSignals(QObject):
    """任务管理器信号类"""

    # 任务信号
    task_submitted = pyqtSignal(str)           # 任务提交
    task_started = pyqtSignal(str)             # 任务开始
    task_progress = pyqtSignal(str, int, str)  # 任务进度
    task_completed = pyqtSignal(str, Any)      # 任务完成
    task_failed = pyqtSignal(str, str)         # 任务失败
    task_cancelled = pyqtSignal(str)           # 任务取消

    # 管理信号
    manager_started = pyqtSignal()              # 管理器启动
    manager_stopped = pyqtSignal()              # 管理器停止
    queue_changed = pyqtSignal(int)             # 队列变化
    stats_updated = pyqtSignal(dict)            # 统计更新

    # 系统信号
    error_occurred = pyqtSignal(str)            # 系统错误
    performance_data = pyqtSignal(dict)          # 性能数据

class TaskWorker(QObject):
    """任务工作者"""

    def __init__(self, worker_id: str):
        super().__init__()
        self.worker_id = worker_id
        self.current_task = None
        self.is_busy = False
        self.performance_stats = {
            'tasks_completed': 0,
            'tasks_failed': 0,
            'total_work_time': 0.0,
            'average_task_time': 0.0
        }

    def execute_task(self, task: Task) -> Any:
        """执行任务"""
        self.current_task = task
        self.is_busy = True

        start_time = time.time()
        try:
            # 发射任务开始信号
            task.status = TaskStatus.RUNNING

            # 执行任务函数
            if task.timeout > 0:
                # 带超时的执行（简化实现）
                result = self._execute_with_timeout(task)
            else:
                result = task.func(*task.args, **task.kwargs)

            # 更新性能统计
            execution_time = time.time() - start_time
            self._update_performance_stats(execution_time, True)

            return result

        except Exception as e:
            # 更新性能统计
            execution_time = time.time() - start_time
            self._update_performance_stats(execution_time, False)
            raise e
        finally:
            self.current_task = None
            self.is_busy = False

    def _execute_with_timeout(self, task: Task) -> Any:
        """带超时的任务执行"""
        # 这里使用简化的超时实现
        # 实际生产环境中可能需要更复杂的超时机制
        result_queue = queue.Queue()
        exception_queue = queue.Queue()

        def worker():
            try:
                result = task.func(*task.args, **task.kwargs)
                result_queue.put(result)
            except Exception as e:
                exception_queue.put(e)

        # 启动工作线程
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

        # 等待结果或超时
        thread.join(timeout=task.timeout)

        if thread.is_alive():
            # 超时
            raise TimeoutError(f"任务超时 ({task.timeout}秒)")

        # 检查结果
        if not exception_queue.empty():
            raise exception_queue.get()

        if not result_queue.empty():
            return result_queue.get()

        raise RuntimeError("任务执行异常：无结果返回")

    def _update_performance_stats(self, execution_time: float, success: bool):
        """更新性能统计"""
        if success:
            self.performance_stats['tasks_completed'] += 1
        else:
            self.performance_stats['tasks_failed'] += 1

        self.performance_stats['total_work_time'] += execution_time
        total_tasks = (self.performance_stats['tasks_completed'] +
                       self.performance_stats['tasks_failed'])

        if total_tasks > 0:
            self.performance_stats['average_task_time'] = (
                self.performance_stats['total_work_time'] / total_tasks
            )

class TaskManager(QObject):
    """任务管理器"""

    def __init__(self, max_workers: int = 4):
        super().__init__()
        self.max_workers = max_workers
        self.signals = TaskManagerSignals()

        # 任务队列（优先级队列）
        self.task_queue = queue.PriorityQueue()
        self.pending_tasks: Dict[str, Task] = {}
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: Dict[str, Task] = {}

        # 工作者管理
        self.workers: List[TaskWorker] = []
        self.worker_threads: List[QThread] = []

        # 控制状态
        self.is_running = False
        self.is_paused = False

        # 统计信息
        self.stats = {
            'total_submitted': 0,
            'total_completed': 0,
            'total_failed': 0,
            'total_cancelled': 0,
            'average_wait_time': 0.0,
            'average_execution_time': 0.0,
            'queue_size': 0,
            'active_workers': 0
        }

        # 线程安全
        self.mutex = QMutex()

        # 性能监控定时器
        self.performance_timer = QTimer()
        self.performance_timer.timeout.connect(self._update_performance_metrics)
        self.performance_timer.setInterval(1000)  # 每秒更新

    def start(self):
        """启动任务管理器"""
        if self.is_running:
            return

        self.is_running = True

        # 创建工作者
        for i in range(self.max_workers):
            worker = TaskWorker(f"Worker-{i+1}")
            self.workers.append(worker)

            # 为每个工作者创建一个线程
            worker_thread = QThread()
            worker.moveToThread(worker_thread)

            # 连接工作者完成信号（如果需要）
            self.worker_threads.append(worker_thread)
            worker_thread.start()

        # 启动任务处理循环
        self._start_processing_loop()

        # 启动性能监控
        self.performance_timer.start()

        self.signals.manager_started.emit()
        print(f"🚀 任务管理器已启动，工作者数量: {self.max_workers}")

    def stop(self):
        """停止任务管理器"""
        if not self.is_running:
            return

        self.is_running = False
        self.performance_timer.stop()

        # 等待所有工作者线程完成
        for thread in self.worker_threads:
            thread.quit()
            thread.wait(3000)  # 等待3秒

        self.worker_threads.clear()
        self.workers.clear()

        self.signals.manager_stopped.emit()
        print("⏹️ 任务管理器已停止")

    def submit_task(self,
                     func: Callable,
                     name: str = None,
                     args: tuple = (),
                     kwargs: dict = None,
                     priority: TaskPriority = TaskPriority.NORMAL,
                     max_retries: int = 3,
                     timeout: float = 30.0) -> str:
        """提交任务"""
        if kwargs is None:
            kwargs = {}

        if name is None:
            name = func.__name__

        # 创建任务
        task_id = str(uuid.uuid4())
        task = Task(
            id=task_id,
            name=name,
            func=func,
            args=args,
            kwargs=kwargs,
            priority=priority,
            max_retries=max_retries,
            timeout=timeout
        )

        with QMutexLocker(self.mutex):
            self.pending_tasks[task_id] = task
            self.task_queue.put((priority.value, task_id, task))
            self.stats['total_submitted'] += 1

        self.signals.task_submitted.emit(task_id)
        print(f"📝 任务已提交: {name} (ID: {task_id[:8]}...)")

        return task_id

    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        with QMutexLocker(self.mutex):
            if task_id in self.pending_tasks:
                task = self.pending_tasks[task_id]
                task.status = TaskStatus.CANCELLED
                self.completed_tasks[task_id] = task
                del self.pending_tasks[task_id]
                self.stats['total_cancelled'] += 1

                self.signals.task_cancelled.emit(task_id)
                print(f"❌ 任务已取消: {task.name}")
                return True

        return False

    def get_task_status(self, task_id: str) -> Optional[Task]:
        """获取任务状态"""
        with QMutexLocker(self.mutex):
            if task_id in self.pending_tasks:
                return self.pending_tasks[task_id]
            elif task_id in self.running_tasks:
                return self.running_tasks[task_id]
            elif task_id in self.completed_tasks:
                return self.completed_tasks[task_id]

        return None

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        with QMutexLocker(self.mutex):
            self.stats['queue_size'] = len(self.pending_tasks)
            self.stats['active_workers'] = sum(1 for w in self.workers if w.is_busy)

            return self.stats.copy()

    def _start_processing_loop(self):
        """启动任务处理循环"""
        def processing_loop():
            while self.is_running:
                try:
                    # 获取任务
                    try:
                        _, task_id, task = self.task_queue.get(timeout=1.0)
                    except queue.Empty:
                        continue

                    with QMutexLocker(self.mutex):
                        if task_id not in self.pending_tasks:
                            continue  # 任务可能已被取消

                        # 移动到运行任务
                        del self.pending_tasks[task_id]
                        self.running_tasks[task_id] = task

                    # 处理任务
                    self._process_task(task)

                except Exception as e:
                    print(f"❌ 任务处理循环错误: {e}")
                    self.signals.error_occurred.emit(f"处理循环错误: {e}")

        # 在新线程中运行处理循环
        processing_thread = threading.Thread(target=processing_loop, daemon=True)
        processing_thread.start()

    def _process_task(self, task: Task):
        """处理单个任务"""
        try:
            print(f"🔄 开始处理任务: {task.name}")

            # 发射任务开始信号
            self.signals.task_started.emit(task.id)

            # 模拟进度更新
            progress_timer = QTimer()
            progress_timer.timeout.connect(
                lambda: self._simulate_progress(task)
            )
            progress_timer.start(500)

            # 查找空闲工作者
            available_worker = None
            for worker in self.workers:
                if not worker.is_busy:
                    available_worker = worker
                    break

            if available_worker:
                # 执行任务
                result = available_worker.execute_task(task)
                task.result = result
                task.status = TaskStatus.COMPLETED

                # 更新统计
                self.stats['total_completed'] += 1

                # 发射完成信号
                self.signals.task_completed.emit(task.id, result)
                print(f"✅ 任务完成: {task.name}")

            else:
                # 没有可用工作者，等待
                print(f"⏳ 等待可用工作者处理: {task.name}")
                time.sleep(0.5)
                self._process_task(task)  # 重新尝试

        except Exception as e:
            task.error = e
            task.status = TaskStatus.FAILED

            # 检查是否需要重试
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                task.status = TaskStatus.PENDING

                print(f"🔄 任务失败，准备重试: {task.name} (第{task.retry_count}次)")

                # 重新加入队列
                self.task_queue.put((task.priority.value, task.id, task))

                with QMutexLocker(self.mutex):
                    self.running_tasks.pop(task.id, None)
                    self.pending_tasks[task.id] = task
            else:
                # 超过最大重试次数
                self.stats['total_failed'] += 1
                self.signals.task_failed.emit(task.id, str(e))
                print(f"❌ 任务最终失败: {task.name} - {e}")

        finally:
            # 清理
            if hasattr(self, '_current_task') and self._current_task == task:
                self._current_task = None

            # 移动到完成任务
            with QMutexLocker(self.mutex):
                if task.id in self.running_tasks:
                    del self.running_tasks[task.id]
                self.completed_tasks[task.id] = task

    def _simulate_progress(self, task: Task):
        """模拟任务进度"""
        if task.status == TaskStatus.RUNNING:
            task.progress = min(task.progress + random.randint(5, 15), 95)
            progress_msg = f"处理中... {task.progress}%"
            self.signals.task_progress.emit(task.id, task.progress, progress_msg)

    def _update_performance_metrics(self):
        """更新性能指标"""
        stats = self.get_statistics()
        self.signals.stats_updated.emit(stats)

        # 发射性能数据
        performance_data = {
            'timestamp': time.time(),
            'stats': stats,
            'worker_performance': [w.performance_stats for w in self.workers]
        }
        self.signals.performance_data.emit(performance_data)

class TaskManagerGUI(QWidget):
    """任务管理器 GUI"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("多线程任务管理器 - 综合实践示例")
        self.setGeometry(100, 100, 1200, 800)

        self.init_ui()
        self.setup_task_manager()

    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()

        # 标题
        title = QLabel("🎯 多线程任务管理器 - 综合实践示例")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)

        # 左侧控制面板
        control_panel = self.create_control_panel()
        splitter.addWidget(control_panel)

        # 右侧监控面板
        monitor_panel = self.create_monitor_panel()
        splitter.addWidget(monitor_panel)

        splitter.setSizes([400, 800])
        layout.addWidget(splitter)

        # 状态栏
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("background-color: #f0f0f0; padding: 5px; border: 1px solid #ccc;")
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def create_control_panel(self):
        """创建控制面板"""
        panel = QWidget()
        layout = QVBoxLayout()

        # 管理器控制
        manager_group = QGroupBox("管理器控制")
        manager_layout = QHBoxLayout()

        self.start_btn = QPushButton("启动管理器")
        self.start_btn.clicked.connect(self.start_manager)

        self.stop_btn = QPushButton("停止管理器")
        self.stop_btn.clicked.connect(self.stop_manager)
        self.stop_btn.setEnabled(False)

        manager_layout.addWidget(self.start_btn)
        manager_layout.addWidget(self.stop_btn)
        manager_group.setLayout(manager_layout)
        layout.addWidget(manager_group)

        # 任务提交
        task_group = QGroupBox("任务提交")
        task_layout = QVBoxLayout()

        # 任务类型选择
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("任务类型:"))

        self.task_type_combo = QComboBox()
        self.task_type_combo.addItems(["CPU密集型", "I/O密集型", "混合型", "快速任务"])
        type_layout.addWidget(self.task_type_combo)
        task_layout.addLayout(type_layout)

        # 任务参数
        param_layout = QHBoxLayout()
        param_layout.addWidget(QLabel("任务数量:"))

        self.task_count_spin = QSpinBox()
        self.task_count_spin.setRange(1, 20)
        self.task_count_spin.setValue(5)
        param_layout.addWidget(self.task_count_spin)

        param_layout.addWidget(QLabel("超时(秒):"))

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 60)
        self.timeout_spin.setValue(10)
        param_layout.addWidget(self.timeout_spin)
        task_layout.addLayout(param_layout)

        # 优先级选择
        priority_layout = QHBoxLayout()
        priority_layout.addWidget(QLabel("优先级:"))

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["低", "普通", "高", "紧急"])
        priority_layout.addWidget(self.priority_combo)
        task_layout.addLayout(priority_layout)

        # 提交按钮
        self.submit_btn = QPushButton("提交任务")
        self.submit_btn.clicked.connect(self.submit_tasks)
        self.submit_btn.setStyleSheet("font-size: 14px; padding: 8px;")
        task_layout.addWidget(self.submit_btn)

        # 清理按钮
        self.clear_btn = QPushButton("清空完成任务")
        self.clear_btn.clicked.connect(self.clear_completed_tasks)
        task_layout.addWidget(self.clear_btn)

        task_group.setLayout(task_layout)
        layout.addWidget(task_group)

        # 统计信息
        stats_group = QGroupBox("统计信息")
        stats_layout = QVBoxLayout()

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(200)
        stats_layout.addWidget(self.stats_text)

        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        layout.addStretch()
        panel.setLayout(layout)

        return panel

    def create_monitor_panel(self):
        """创建监控面板"""
        panel = QWidget()
        layout = QVBoxLayout()

        # 创建选项卡
        self.monitor_tabs = QTabWidget()

        # 任务列表选项卡
        task_list_tab = QWidget()
        self.setup_task_list_tab(task_list_tab)
        self.monitor_tabs.addTab(task_list_tab, "任务列表")

        # 性能监控选项卡
        performance_tab = QWidget()
        self.setup_performance_tab(performance_tab)
        self.monitor_tabs.addTab(performance_tab, "性能监控")

        # 日志选项卡
        log_tab = QWidget()
        self.setup_log_tab(log_tab)
        self.monitor_tabs.addTab(log_tab, "系统日志")

        layout.addWidget(self.monitor_tabs)
        panel.setLayout(layout)

        return panel

    def setup_task_list_tab(self, tab):
        """设置任务列表选项卡"""
        layout = QVBoxLayout()

        # 任务表格
        self.task_table = QTableWidget()
        self.task_table.setColumnCount(7)
        self.task_table.setHorizontalHeaderLabels([
            "ID", "名称", "状态", "优先级", "进度", "重试次数", "结果"
        ])

        # 设置表格属性
        header = self.task_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        self.task_table.setAlternatingRowColors(True)

        layout.addWidget(self.task_table)

        tab.setLayout(layout)

    def setup_performance_tab(self, tab):
        """设置性能监控选项卡"""
        layout = QVBoxLayout()

        # 性能图表占位符
        self.performance_chart = QTextEdit()
        self.performance_chart.setReadOnly(True)
        self.performance_chart.setPlaceholderText("性能监控数据将在这里显示...")
        self.performance_chart.setMaximumHeight(300)
        layout.addWidget(self.performance_chart)

        # 工作者性能
        worker_group = QGroupBox("工作者性能")
        worker_layout = QVBoxLayout()

        self.worker_text = QTextEdit()
        self.worker_text.setReadOnly(True)
        self.worker_text.setMaximumHeight(200)
        worker_layout.addWidget(self.worker_text)

        worker_group.setLayout(worker_layout)
        layout.addWidget(worker_group)

        tab.setLayout(layout)

    def setup_log_tab(self, tab):
        """设置日志选项卡"""
        layout = QVBoxLayout()

        # 日志显示
        self.log_text = QTextEdit()
        self.log_text.setPlaceholderText("系统日志将在这里显示...")

        layout.addWidget(self.log_text)
        tab.setLayout(layout)

    def setup_task_manager(self):
        """设置任务管理器"""
        self.task_manager = TaskManager(max_workers=4)

        # 连接信号
        self.task_manager.signals.task_submitted.connect(self.on_task_submitted)
        self.task_manager.signals.task_started.connect(self.on_task_started)
        self.task_manager.signals.task_progress.connect(self.on_task_progress)
        self.task_manager.signals.task_completed.connect(self.on_task_completed)
        self.task_manager.signals.task_failed.connect(self.on_task_failed)
        self.task_manager.signals.task_cancelled.connect(self.on_task_cancelled)
        self.task_manager.signals.manager_started.connect(self.on_manager_started)
        self.task_manager.signals.manager_stopped.connect(self.on_manager_stopped)
        self.task_manager.signals.stats_updated.connect(self.on_stats_updated)
        self.task_manager.signals.error_occurred.connect(self.on_error_occurred)

    def add_log(self, message: str):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

    def update_task_table(self):
        """更新任务表格"""
        # 获取所有任务
        all_tasks = {}
        all_tasks.update(self.task_manager.pending_tasks)
        all_tasks.update(self.task_manager.running_tasks)
        all_tasks.update(self.task_manager.completed_tasks)

        # 清空表格
        self.task_table.setRowCount(0)

        # 填充表格
        for row, (task_id, task) in enumerate(all_tasks.items()):
            self.task_table.insertRow(row)

            # ID
            self.task_table.setItem(row, 0, QTableWidgetItem(task_id[:8] + "..."))

            # 名称
            self.task_table.setItem(row, 1, QTableWidgetItem(task.name))

            # 状态
            status_item = QTableWidgetItem(task.status.value)
            if task.status == TaskStatus.COMPLETED:
                status_item.setStyleSheet("color: green;")
            elif task.status == TaskStatus.FAILED:
                status_item.setStyleSheet("color: red;")
            elif task.status == TaskStatus.RUNNING:
                status_item.setStyleSheet("color: blue;")
            self.task_table.setItem(row, 2, status_item)

            # 优先级
            priority_text = {
                TaskPriority.URGENT: "紧急",
                TaskPriority.HIGH: "高",
                TaskPriority.NORMAL: "普通",
                TaskPriority.LOW: "低"
            }
            self.task_table.setItem(row, 3, QTableWidgetItem(priority_text[task.priority]))

            # 进度
            progress_item = QProgressBar()
            progress_item.setValue(task.progress)
            self.task_table.setCellWidget(row, 4, progress_item)

            # 重试次数
            self.task_table.setItem(row, 5, QTableWidgetItem(str(task.retry_count)))

            # 结果
            result_text = "N/A"
            if task.result is not None:
                result_text = str(task.result)[:50] + "..." if len(str(task.result)) > 50 else str(task.result)
            self.task_table.setItem(row, 6, QTableWidgetItem(result_text))

    # 信号槽方法
    @pyqtSlot(str)
    def on_task_submitted(self, task_id):
        """任务提交信号"""
        self.add_log(f"📝 任务已提交: {task_id[:8]}...")
        self.update_task_table()

    @pyqtSlot(str)
    def on_task_started(self, task_id):
        """任务开始信号"""
        self.add_log(f"🔄 任务开始: {task_id[:8]}...")
        self.update_task_table()

    @pyqtSlot(str, int, str)
    def on_task_progress(self, task_id, progress, message):
        """任务进度信号"""
        self.add_log(f"📈 {task_id[:8]}... {message}")
        self.update_task_table()

    @pyqtSlot(str, Any)
    def on_task_completed(self, task_id, result):
        """任务完成信号"""
        self.add_log(f"✅ 任务完成: {task_id[:8]}...")
        self.update_task_table()

    @pyqtSlot(str, str)
    def on_task_failed(self, task_id, error):
        """任务失败信号"""
        self.add_log(f"❌ 任务失败: {task_id[:8]}... - {error}")
        self.update_task_table()

    @pyqtSlot(str)
    def on_task_cancelled(self, task_id):
        """任务取消信号"""
        self.add_log(f"⏹️ 任务取消: {task_id[:8]}...")
        self.update_task_table()

    @pyqtSlot()
    def on_manager_started(self):
        """管理器启动信号"""
        self.add_log("🚀 任务管理器已启动")
        self.status_label.setText("状态: 运行中")
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.submit_btn.setEnabled(True)

    @pyqtSlot()
    def on_manager_stopped(self):
        """管理器停止信号"""
        self.add_log("⏹️ 任务管理器已停止")
        self.status_label.setText("状态: 已停止")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.submit_btn.setEnabled(False)

    @pyqtSlot(dict)
    def on_stats_updated(self, stats):
        """统计更新信号"""
        # 更新统计显示
        stats_text = f"""
📊 任务统计信息:

总提交数: {stats['total_submitted']}
已完成数: {stats['total_completed']}
失败数: {stats['total_failed']}
取消数: {stats['total_cancelled']}

队列大小: {stats['queue_size']}
活跃工作者: {stats['active_workers']}/{self.task_manager.max_workers}

平均等待时间: {stats['average_wait_time']:.2f}秒
平均执行时间: {stats['average_execution_time']:.2f}秒

成功率: {stats['total_completed']/(stats['total_submitted'] or 1)*100:.1f}%
        """
        self.stats_text.setText(stats_text)

    @pyqtSlot(str)
    def on_error_occurred(self, error):
        """错误发生信号"""
        self.add_log(f"❌ 错误: {error}")

    # 控制方法
    def start_manager(self):
        """启动管理器"""
        self.task_manager.start()

    def stop_manager(self):
        """停止管理器"""
        self.task_manager.stop()

    def submit_tasks(self):
        """提交任务"""
        task_type = self.task_type_combo.currentText()
        task_count = self.task_count_spin.value()
        timeout = self.timeout_spin.value()

        # 优先级映射
        priority_map = {
            "低": TaskPriority.LOW,
            "普通": TaskPriority.NORMAL,
            "高": TaskPriority.HIGH,
            "紧急": TaskPriority.URGENT
        }
        priority = priority_map[self.priority_combo.currentText()]

        # 创建任务函数
        def create_task_function(task_type):
            if task_type == "CPU密集型":
                return lambda: sum(i * i for i in range(10000))
            elif task_type == "I/O密集型":
                return lambda: time.sleep(random.uniform(1, 3))
            elif task_type == "混合型":
                def mixed_task():
                    time.sleep(random.uniform(0.5, 1.5))  # I/O
                    return sum(i * i for i in range(1000))    # CPU
                return mixed_task
            else:  # 快速任务
                return lambda: random.randint(1, 100)

        task_func = create_task_function(task_type)

        # 提交多个任务
        for i in range(task_count):
            task_name = f"{task_type}-{i+1}"
            self.task_manager.submit_task(
                func=task_func,
                name=task_name,
                priority=priority,
                timeout=timeout
            )

    def clear_completed_tasks(self):
        """清空完成的任务"""
        with QMutexLocker(self.task_manager.mutex):
            self.task_manager.completed_tasks.clear()

        self.add_log("🧹 已清空完成的任务")
        self.update_task_table()

def main():
    """主函数"""
    print("🚀 启动多线程任务管理器综合实践程序")
    print("这个程序展示了完整的多线程任务管理系统")
    print()

    # 创建 QApplication
    app = QApplication(sys.argv)

    try:
        # 创建并显示窗口
        window = TaskManagerGUI()
        window.show()

        print("\n🖥️ GUI 演示窗口已启动！")
        print("请在窗口中体验任务管理功能")
        print("建议按以下顺序操作：")
        print("1. 点击'启动管理器'")
        print("2. 选择任务类型并提交任务")
        print("3. 观察任务执行过程")
        print("4. 查看性能监控数据")
        print("5. 体验完整的任务管理流程")

        return app.exec_()

    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())