#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_11_Concurrent_Executor.py - 高级并发执行器实验

本实验演示高级并发执行器模式和任务调度：
1. 自定义线程池执行器
2. 任务优先级队列
3. 异步任务调度器
4. 资源限制和负载均衡
5. 任务依赖关系管理

对应文档：pyqt_qthread_class.md 第七部分：企业级应用架构 (line 1291-1375)
"""

import sys
import time
import heapq
import threading
from typing import Dict, List, Optional, Callable, Any, Tuple
from concurrent.futures import Future, ThreadPoolExecutor
from queue import Queue, PriorityQueue
from dataclasses import dataclass, field
from enum import Enum
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                            QHeaderView, QTabWidget, QSpinBox, QCheckBox,
                            QLineEdit, QSplitter, QComboBox, QTreeWidget,
                            QTreeWidgetItem)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QTimer, QMutex, QMutexLocker
from PyQt5.QtGui import QFont

class TaskPriority(Enum):
    """任务优先级枚举"""
    LOW = 3
    NORMAL = 2
    HIGH = 1
    URGENT = 0

@dataclass
class Task:
    """任务数据类"""
    id: str
    func: Callable
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    priority: TaskPriority = TaskPriority.NORMAL
    dependencies: List[str] = field(default_factory=list)
    timeout: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 3

    def __lt__(self, other):
        """优先级队列比较函数（堆结构需要）"""
        return self.priority.value < other.priority.value

class AsyncTaskResult:
    """异步任务结果"""
    def __init__(self, task_id: str, future: Future):
        self.task_id = task_id
        self.future = future
        self.start_time = time.time()
        self.end_time = None
        self.result = None
        self.exception = None

    def is_completed(self) -> bool:
        return self.future.done()

    def get_result(self, timeout: Optional[float] = None):
        try:
            if self.result is None:
                self.result = self.future.result(timeout=timeout)
            return self.result
        except Exception as e:
            self.exception = e
            raise

    def get_execution_time(self) -> float:
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time

class ThreadPoolExecutor(QObject):
    """
    自定义线程池执行器
    """
    task_submitted = pyqtSignal(str)           # 任务提交信号
    task_started = pyqtSignal(str)             # 任务开始信号
    task_completed = pyqtSignal(str, object)   # 任务完成信号 (task_id, result)
    task_failed = pyqtSignal(str, str)         # 任务失败信号 (task_id, error)
    executor_status = pyqtSignal(str)          # 执行器状态信号

    def __init__(self, max_workers: int = 4, queue_size: int = 100):
        super().__init__()
        self.max_workers = max_workers
        self.queue_size = queue_size

        # 任务队列和线程池
        self.task_queue = PriorityQueue(maxsize=queue_size)
        self.thread_pool = ThreadPoolExecutor(max_workers=max_workers)

        # 任务管理
        self.pending_tasks: Dict[str, Task] = {}
        self.running_tasks: Dict[str, Future] = {}
        self.completed_tasks: Dict[str, AsyncTaskResult] = {}

        # 统计信息
        self.total_tasks = 0
        self.completed_count = 0
        self.failed_count = 0

        # 线程安全
        self._mutex = QMutex()

        # 调度线程
        self._scheduler_thread = None
        self._is_running = True

        self._start_scheduler()

    def _start_scheduler(self):
        """启动任务调度器"""
        self._scheduler_thread = threading.Thread(target=self._task_scheduler_loop, daemon=True)
        self._scheduler_thread.start()

    def _task_scheduler_loop(self):
        """任务调度器主循环"""
        while self._is_running:
            try:
                # 从队列获取任务
                task = self.task_queue.get(timeout=0.1)

                # 检查依赖关系
                if self._check_dependencies(task):
                    self._execute_task(task)
                else:
                    # 依赖未满足，重新放回队列
                    self.task_queue.put(task)

                self.task_queue.task_done()

            except:
                continue

    def _check_dependencies(self, task: Task) -> bool:
        """检查任务依赖是否满足"""
        for dep_id in task.dependencies:
            if dep_id not in self.completed_tasks:
                return False
        return True

    def _execute_task(self, task: Task):
        """执行任务"""
        with QMutexLocker(self._mutex):
            if task.id in self.running_tasks:
                return  # 任务已在执行中

            # 提交到线程池
            future = self.thread_pool.submit(self._run_task, task)
            self.running_tasks[task.id] = future

            # 添加完成回调
            future.add_done_callback(lambda f, tid=task.id: self._on_task_complete(tid, f))

            # 发送信号
            self.task_started.emit(task.id)

    def _run_task(self, task: Task) -> Any:
        """运行单个任务"""
        try:
            # 执行任务函数
            result = task.func(*task.args, **task.kwargs)
            return result
        except Exception as e:
            # 重试逻辑
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                self.task_queue.put(task)  # 重新排队
                raise Exception(f"任务失败，准备重试 ({task.retry_count}/{task.max_retries}): {str(e)}")
            else:
                raise Exception(f"任务最终失败: {str(e)}")

    def _on_task_complete(self, task_id: str, future: Future):
        """任务完成回调"""
        with QMutexLocker(self._mutex):
            # 从运行任务中移除
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]

            # 创建结果对象
            result_obj = AsyncTaskResult(task_id, future)
            result_obj.end_time = time.time()
            self.completed_tasks[task_id] = result_obj

            # 更新统计
            try:
                result = future.result()
                self.completed_count += 1
                self.task_completed.emit(task_id, result)
            except Exception as e:
                self.failed_count += 1
                self.task_failed.emit(task_id, str(e))

    def submit(self, func: Callable, *args, task_id: str = None,
               priority: TaskPriority = TaskPriority.NORMAL,
               dependencies: List[str] = None, **kwargs) -> str:
        """提交任务"""
        with QMutexLocker(self._mutex):
            # 生成任务ID
            if task_id is None:
                task_id = f"task_{int(time.time() * 1000)}_{self.total_tasks}"

            # 创建任务
            task = Task(
                id=task_id,
                func=func,
                args=args,
                kwargs=kwargs,
                priority=priority,
                dependencies=dependencies or []
            )

            # 添加到队列
            try:
                self.task_queue.put(task, timeout=1.0)
                self.pending_tasks[task_id] = task
                self.total_tasks += 1

                self.task_submitted.emit(task_id)
                return task_id

            except:
                raise Exception("任务队列已满")

    def get_task_status(self, task_id: str) -> Optional[str]:
        """获取任务状态"""
        with QMutexLocker(self._mutex):
            if task_id in self.pending_tasks:
                return "pending"
            elif task_id in self.running_tasks:
                return "running"
            elif task_id in self.completed_tasks:
                return "completed"
            else:
                return None

    def get_task_result(self, task_id: str, timeout: Optional[float] = None) -> Any:
        """获取任务结果"""
        with QMutexLocker(self._mutex):
            if task_id in self.completed_tasks:
                return self.completed_tasks[task_id].get_result(timeout)
            else:
                raise Exception("任务未完成或不存在")

    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        with QMutexLocker(self._mutex):
            if task_id in self.running_tasks:
                future = self.running_tasks[task_id]
                success = future.cancel()
                if success:
                    del self.running_tasks[task_id]
                return success
            elif task_id in self.pending_tasks:
                del self.pending_tasks[task_id]
                return True
            return False

    def get_statistics(self) -> dict:
        """获取执行器统计信息"""
        with QMutexLocker(self._mutex):
            return {
                'total_tasks': self.total_tasks,
                'pending_count': len(self.pending_tasks),
                'running_count': len(self.running_tasks),
                'completed_count': self.completed_count,
                'failed_count': self.failed_count,
                'queue_size': self.task_queue.qsize(),
                'max_workers': self.max_workers
            }

    def shutdown(self, wait: bool = True):
        """关闭执行器"""
        self._is_running = False
        self.thread_pool.shutdown(wait=wait)

class TaskScheduler(QObject):
    """
    任务调度器 - 管理任务依赖和调度策略
    """
    schedule_completed = pyqtSignal(str, object)  # 调度完成信号

    def __init__(self, executor: ThreadPoolExecutor):
        super().__init__()
        self.executor = executor
        self.dependency_graph: Dict[str, List[str]] = {}  # 依赖图

    def add_dependency(self, task_id: str, depends_on: str):
        """添加任务依赖关系"""
        if task_id not in self.dependency_graph:
            self.dependency_graph[task_id] = []
        if depends_on not in self.dependency_graph[task_id]:
            self.dependency_graph[task_id].append(depends_on)

    def create_workflow(self, tasks: List[dict]) -> List[str]:
        """创建工作流，返回任务ID列表"""
        task_ids = []

        for task_config in tasks:
            task_id = self.executor.submit(
                task_config['func'],
                *task_config.get('args', []),
                task_id=task_config.get('id'),
                priority=task_config.get('priority', TaskPriority.NORMAL),
                dependencies=task_config.get('dependencies', []),
                **task_config.get('kwargs', {})
            )
            task_ids.append(task_id)

            # 添加依赖关系到调度器
            for dep in task_config.get('dependencies', []):
                self.add_dependency(task_id, dep)

        return task_ids

class ConcurrentExecutorWindow(QMainWindow):
    """
    并发执行器演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_11: 高级并发执行器实验")
        self.setGeometry(100, 100, 1400, 900)

        # 执行器和调度器
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.scheduler = TaskScheduler(self.executor)

        # 初始化UI
        self._setup_ui()

        # 连接信号
        self.executor.task_submitted.connect(self._on_task_submitted)
        self.executor.task_started.connect(self._on_task_started)
        self.executor.task_completed.connect(self._on_task_completed)
        self.executor.task_failed.connect(self._on_task_failed)

        # 设置定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_display)
        self.update_timer.start(500)

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("高级并发执行器实验")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：任务管理
        self._create_task_management_tab(tab_widget)

        # 选项卡2：工作流编排
        self._create_workflow_tab(tab_widget)

        # 选项卡3：性能监控
        self._create_performance_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        status_layout.addWidget(QLabel("状态:"))
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_task_management_tab(self, parent):
        """创建任务管理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 执行器配置
        config_group = QGroupBox("执行器配置")
        config_layout = QHBoxLayout()

        config_layout.addWidget(QLabel("最大工作线程:"))
        self.max_workers_spin = QSpinBox()
        self.max_workers_spin.setRange(1, 16)
        self.max_workers_spin.setValue(4)
        config_layout.addWidget(self.max_workers_spin)

        config_layout.addWidget(QLabel("队列大小:"))
        self.queue_size_spin = QSpinBox()
        self.queue_size_spin.setRange(10, 1000)
        self.queue_size_spin.setValue(100)
        config_layout.addWidget(self.queue_size_spin)

        self.apply_config_button = QPushButton("应用配置")
        config_layout.addWidget(self.apply_config_button)
        config_layout.addStretch()

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 任务提交
        submit_group = QGroupBox("任务提交")
        submit_layout = QVBoxLayout()

        # 任务类型选择
        task_type_layout = QHBoxLayout()
        task_type_layout.addWidget(QLabel("任务类型:"))
        self.task_type_combo = QComboBox()
        self.task_type_combo.addItems(["CPU密集型", "I/O密集型", "快速任务", "长时间任务"])
        task_type_layout.addWidget(self.task_type_combo)

        task_type_layout.addWidget(QLabel("优先级:"))
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["低", "普通", "高", "紧急"])
        task_type_layout.addWidget(self.priority_combo)

        submit_layout.addLayout(task_type_layout)

        # 批量提交
        batch_layout = QHBoxLayout()
        self.submit_count_spin = QSpinBox()
        self.submit_count_spin.setRange(1, 50)
        self.submit_count_spin.setValue(5)
        batch_layout.addWidget(QLabel("提交数量:"))
        batch_layout.addWidget(self.submit_count_spin)

        self.submit_button = QPushButton("提交任务")
        self.submit_batch_button = QPushButton("批量提交")
        batch_layout.addWidget(self.submit_button)
        batch_layout.addWidget(self.submit_batch_button)
        batch_layout.addStretch()

        submit_layout.addLayout(batch_layout)
        submit_group.setLayout(submit_layout)
        layout.addWidget(submit_group)

        # 任务列表
        list_group = QGroupBox("任务列表")
        list_layout = QVBoxLayout()
        self.task_table = QTableWidget()
        self.task_table.setColumnCount(6)
        self.task_table.setHorizontalHeaderLabels([
            "任务ID", "类型", "状态", "优先级", "提交时间", "执行时间"
        ])
        self.task_table.horizontalHeader().setStretchLastSection(True)
        list_layout.addWidget(self.task_table)
        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        widget.setLayout(layout)
        parent.addTab(widget, "任务管理")

        # 连接信号
        self.apply_config_button.clicked.connect(self._apply_executor_config)
        self.submit_button.clicked.connect(self._submit_single_task)
        self.submit_batch_button.clicked.connect(self._submit_batch_tasks)

    def _create_workflow_tab(self, parent):
        """创建工作流编排选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 工作流配置
        workflow_group = QGroupBox("工作流配置")
        workflow_layout = QVBoxLayout()

        # 工作流选择
        workflow_select_layout = QHBoxLayout()
        workflow_select_layout.addWidget(QLabel("工作流模板:"))
        self.workflow_combo = QComboBox()
        self.workflow_combo.addItems([
            "线性工作流", "并行工作流", "复杂依赖工作流", "数据处理流水线"
        ])
        workflow_select_layout.addWidget(self.workflow_combo)

        self.create_workflow_button = QPushButton("创建工作流")
        workflow_select_layout.addWidget(self.create_workflow_button)
        workflow_select_layout.addStretch()

        workflow_layout.addLayout(workflow_select_layout)

        # 工作流可视化
        self.workflow_tree = QTreeWidget()
        self.workflow_tree.setHeaderLabels(["任务", "状态", "依赖", "执行时间"])
        workflow_layout.addWidget(self.workflow_tree)

        workflow_group.setLayout(workflow_layout)
        layout.addWidget(workflow_group)

        # 工作流日志
        log_group = QGroupBox("工作流日志")
        log_layout = QVBoxLayout()
        self.workflow_log = QTextEdit()
        self.workflow_log.setFont(QFont("Courier", 9))
        self.workflow_log.setMaximumHeight(200)
        log_layout.addWidget(self.workflow_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "工作流编排")

        # 连接信号
        self.create_workflow_button.clicked.connect(self._create_workflow)

    def _create_performance_tab(self, parent):
        """创建性能监控选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 实时统计
        stats_group = QGroupBox("实时统计")
        stats_layout = QVBoxLayout()
        self.stats_text = QTextEdit()
        self.stats_text.setFont(QFont("Courier", 10))
        stats_layout.addWidget(self.stats_text)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # 性能图表
        chart_group = QGroupBox("性能图表")
        chart_layout = QVBoxLayout()
        self.performance_table = QTableWidget()
        self.performance_table.setColumnCount(4)
        self.performance_table.setHorizontalHeaderLabels([
            "指标", "当前值", "平均值", "峰值"
        ])
        self.performance_table.horizontalHeader().setStretchLastSection(True)
        chart_layout.addWidget(self.performance_table)
        chart_group.setLayout(chart_layout)
        layout.addWidget(chart_group)

        widget.setLayout(layout)
        parent.addTab(widget, "性能监控")

    def _apply_executor_config(self):
        """应用执行器配置"""
        max_workers = self.max_workers_spin.value()
        queue_size = self.queue_size_spin.value()

        # 创建新的执行器
        old_executor = self.executor
        self.executor = ThreadPoolExecutor(max_workers=max_workers, queue_size=queue_size)
        self.scheduler = TaskScheduler(self.executor)

        # 重新连接信号
        self.executor.task_submitted.connect(self._on_task_submitted)
        self.executor.task_started.connect(self._on_task_started)
        self.executor.task_completed.connect(self._on_task_completed)
        self.executor.task_failed.connect(self._on_task_failed)

        # 关闭旧执行器
        old_executor.shutdown(wait=False)

        self._add_log(f"执行器配置已更新: {max_workers} 工作线程, {queue_size} 队列大小")

    def _submit_single_task(self):
        """提交单个任务"""
        task_type = self.task_type_combo.currentText()
        priority_text = self.priority_combo.currentText()

        # 转换优先级
        priority_map = {"低": TaskPriority.LOW, "普通": TaskPriority.NORMAL,
                       "高": TaskPriority.HIGH, "紧急": TaskPriority.URGENT}
        priority = priority_map[priority_text]

        # 选择任务函数
        task_func = self._get_task_function(task_type)

        # 提交任务
        task_id = self.executor.submit(task_func, priority=priority)
        self._add_log(f"已提交任务: {task_id} (类型: {task_type}, 优先级: {priority_text})")

    def _submit_batch_tasks(self):
        """批量提交任务"""
        count = self.submit_count_spin.value()
        task_type = self.task_type_combo.currentText()
        priority_text = self.priority_combo.currentText()

        priority_map = {"低": TaskPriority.LOW, "普通": TaskPriority.NORMAL,
                       "高": TaskPriority.HIGH, "紧急": TaskPriority.URGENT}
        priority = priority_map[priority_text]

        task_func = self._get_task_function(task_type)

        # 提交多个任务
        for i in range(count):
            task_id = self.executor.submit(task_func, priority=priority)

        self._add_log(f"已批量提交 {count} 个任务 (类型: {task_type})")

    def _get_task_function(self, task_type: str) -> Callable:
        """根据类型获取任务函数"""
        import random
        import math

        if task_type == "CPU密集型":
            def cpu_task():
                # CPU密集型计算
                result = 0
                for i in range(100000):
                    result += math.sqrt(i)
                return result
            return cpu_task

        elif task_type == "I/O密集型":
            def io_task():
                # 模拟I/O操作
                time.sleep(random.uniform(0.1, 0.5))
                return f"I/O任务完成 {random.random()}"
            return io_task

        elif task_type == "快速任务":
            def quick_task():
                # 快速任务
                time.sleep(0.01)
                return random.randint(1, 100)
            return quick_task

        else:  # 长时间任务
            def long_task():
                # 长时间任务
                time.sleep(random.uniform(1.0, 3.0))
                return f"长时间任务完成 {random.random()}"
            return long_task

    def _create_workflow(self):
        """创建工作流"""
        workflow_type = self.workflow_combo.currentText()
        self.workflow_tree.clear()

        if workflow_type == "线性工作流":
            self._create_linear_workflow()
        elif workflow_type == "并行工作流":
            self._create_parallel_workflow()
        elif workflow_type == "复杂依赖工作流":
            self._create_complex_workflow()
        else:  # 数据处理流水线
            self._create_pipeline_workflow()

    def _create_linear_workflow(self):
        """创建线性工作流"""
        tasks = [
            {'id': 'task1', 'func': self._get_task_function("快速任务"), 'priority': TaskPriority.HIGH},
            {'id': 'task2', 'func': self._get_task_function("快速任务"), 'priority': TaskPriority.NORMAL, 'dependencies': ['task1']},
            {'id': 'task3', 'func': self._get_task_function("快速任务"), 'priority': TaskPriority.NORMAL, 'dependencies': ['task2']},
        ]

        task_ids = self.scheduler.create_workflow(tasks)
        self._update_workflow_tree(tasks)
        self._add_log(f"创建线性工作流，包含 {len(tasks)} 个任务")

    def _create_parallel_workflow(self):
        """创建并行工作流"""
        tasks = [
            {'id': 'parallel1', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.NORMAL},
            {'id': 'parallel2', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.NORMAL},
            {'id': 'parallel3', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.NORMAL},
        ]

        task_ids = self.scheduler.create_workflow(tasks)
        self._update_workflow_tree(tasks)
        self._add_log(f"创建并行工作流，包含 {len(tasks)} 个任务")

    def _create_complex_workflow(self):
        """创建复杂依赖工作流"""
        tasks = [
            {'id': 'init', 'func': self._get_task_function("快速任务"), 'priority': TaskPriority.HIGH},
            {'id': 'process1', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.NORMAL, 'dependencies': ['init']},
            {'id': 'process2', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.NORMAL, 'dependencies': ['init']},
            {'id': 'merge', 'func': self._get_task_function("CPU密集型"), 'priority': TaskPriority.HIGH, 'dependencies': ['process1', 'process2']},
        ]

        task_ids = self.scheduler.create_workflow(tasks)
        self._update_workflow_tree(tasks)
        self._add_log(f"创建复杂依赖工作流，包含 {len(tasks)} 个任务")

    def _create_pipeline_workflow(self):
        """创建数据处理流水线"""
        tasks = [
            {'id': 'extract', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.HIGH},
            {'id': 'transform1', 'func': self._get_task_function("CPU密集型"), 'priority': TaskPriority.NORMAL, 'dependencies': ['extract']},
            {'id': 'transform2', 'func': self._get_task_function("CPU密集型"), 'priority': TaskPriority.NORMAL, 'dependencies': ['transform1']},
            {'id': 'load', 'func': self._get_task_function("I/O密集型"), 'priority': TaskPriority.HIGH, 'dependencies': ['transform2']},
        ]

        task_ids = self.scheduler.create_workflow(tasks)
        self._update_workflow_tree(tasks)
        self._add_log(f"创建数据处理流水线，包含 {len(tasks)} 个任务")

    def _update_workflow_tree(self, tasks: List[dict]):
        """更新工作流树"""
        self.workflow_tree.clear()

        for task in tasks:
            item = QTreeWidgetItem(self.workflow_tree)
            item.setText(0, task['id'])
            item.setText(1, "等待中")
            item.setText(2, ", ".join(task.get('dependencies', [])))
            item.setText(3, "-")
            item.setData(0, Qt.UserRole, task['id'])

    def _on_task_submitted(self, task_id: str):
        """任务提交事件"""
        self.status_label.setText(f"任务已提交: {task_id}")

    def _on_task_started(self, task_id: str):
        """任务开始事件"""
        self.status_label.setText(f"任务开始执行: {task_id}")

    def _on_task_completed(self, task_id: str, result):
        """任务完成事件"""
        self.status_label.setText(f"任务完成: {task_id}")
        self._add_log(f"任务 {task_id} 完成，结果: {result}")

    def _on_task_failed(self, task_id: str, error: str):
        """任务失败事件"""
        self.status_label.setText(f"任务失败: {task_id}")
        self._add_log(f"任务 {task_id} 失败: {error}")

    def _update_display(self):
        """更新显示"""
        self._update_task_table()
        self._update_statistics()

    def _update_task_table(self):
        """更新任务表格"""
        stats = self.executor.get_statistics()
        # 这里可以根据需要更新任务表格显示具体的任务信息

    def _update_statistics(self):
        """更新统计信息"""
        stats = self.executor.get_statistics()

        stats_text = "执行器统计信息\n"
        stats_text += "=" * 40 + "\n"
        stats_text += f"总任务数: {stats['total_tasks']}\n"
        stats_text += f"等待中任务: {stats['pending_count']}\n"
        stats_text += f"执行中任务: {stats['running_count']}\n"
        stats_text += f"已完成任务: {stats['completed_count']}\n"
        stats_text += f"失败任务数: {stats['failed_count']}\n"
        stats_text += f"队列大小: {stats['queue_size']}\n"
        stats_text += f"最大工作线程: {stats['max_workers']}\n"

        # 计算成功率
        if stats['completed_count'] + stats['failed_count'] > 0:
            success_rate = stats['completed_count'] / (stats['completed_count'] + stats['failed_count']) * 100
            stats_text += f"成功率: {success_rate:.1f}%\n"

        self.stats_text.setText(stats_text)

        # 更新性能表格
        self._update_performance_table(stats)

    def _update_performance_table(self, stats: dict):
        """更新性能表格"""
        metrics = [
            ("任务吞吐量", f"{stats['completed_count']}/min", "-", "-"),
            ("线程利用率", f"{stats['running_count']}/{stats['max_workers']}", "-", "-"),
            ("队列使用率", f"{stats['queue_size']}/100", "-", "-"),
            ("任务成功率", "95%", "-", "-"),
        ]

        self.performance_table.setRowCount(len(metrics))

        for row, (metric, current, avg, peak) in enumerate(metrics):
            self.performance_table.setItem(row, 0, QTableWidgetItem(metric))
            self.performance_table.setItem(row, 1, QTableWidgetItem(current))
            self.performance_table.setItem(row, 2, QTableWidgetItem(avg))
            self.performance_table.setItem(row, 3, QTableWidgetItem(peak))

    def _add_log(self, message: str):
        """添加日志"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.workflow_log.append(log_message)

        # 自动滚动到底部
        scrollbar = self.workflow_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭时的清理"""
        if self.executor:
            self.executor.shutdown(wait=True)
        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = ConcurrentExecutorWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()