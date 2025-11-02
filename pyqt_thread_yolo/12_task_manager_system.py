#!/usr/bin/env python3
"""
12_task_manager_system.py
多线程任务管理系统

这个程序演示了一个完整的多线程任务管理系统，
包含任务队列、优先级、进度监控等功能。
"""

import sys
import time
import queue
import random
from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum

from PyQt5.QtCore import QThread, pyqtSignal, QObject, QTimer
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QProgressBar,
    QListWidget, QComboBox, QSpinBox, QLineEdit
)

class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "等待中"
    RUNNING = "运行中"
    COMPLETED = "已完成"
    FAILED = "失败"
    CANCELLED = "已取消"

@dataclass
class Task:
    """任务数据类"""
    id: int
    name: str
    duration: float
    priority: int = 1
    status: TaskStatus = TaskStatus.PENDING
    progress: int = 0
    error_message: str = ""
    created_time: float = 0
    started_time: float = 0
    completed_time: float = 0

    def __post_init__(self):
        if self.created_time == 0:
            self.created_time = time.time()

class WorkerThread(QThread):
    """工作线程：执行单个任务"""

    # 信号定义
    task_started = pyqtSignal(int)           # 任务开始
    task_progress = pyqtSignal(int, int)     # 任务进度 (task_id, progress)
    task_completed = pyqtSignal(int, str)    # 任务完成 (task_id, result)
    task_failed = pyqtSignal(int, str)       # 任务失败 (task_id, error)
    task_cancelled = pyqtSignal(int)         # 任务取消 (task_id)

    def __init__(self, task: Task):
        super().__init__()
        self.task = task
        self._cancelled = False

    def run(self):
        """执行任务"""
        self.task.status = TaskStatus.RUNNING
        self.task.started_time = time.time()
        self.task_started.emit(self.task.id)

        try:
            # 模拟任务执行
            steps = 100
            step_duration = self.task.duration / steps

            for i in range(steps + 1):
                if self._cancelled:
                    self.task.status = TaskStatus.CANCELLED
                    self.task.completed_time = time.time()
                    self.task_cancelled.emit(self.task.id)
                    return

                # 模拟工作
                time.sleep(step_duration)
                self.task.progress = i
                self.task_progress.emit(self.task.id, i)

                # 模拟随机错误
                if random.random() < 0.02:  # 2% 错误概率
                    raise Exception(f"随机模拟错误在步骤 {i}")

            # 任务成功完成
            self.task.status = TaskStatus.COMPLETED
            self.task.completed_time = time.time()
            execution_time = self.task.completed_time - self.task.started_time
            result = f"任务 '{self.task.name}' 成功完成 (耗时 {execution_time:.2f}s)"
            self.task_completed.emit(self.task.id, result)

        except Exception as e:
            self.task.status = TaskStatus.FAILED
            self.task.error_message = str(e)
            self.task.completed_time = time.time()
            self.task_failed.emit(self.task.id, str(e))

    def cancel(self):
        """取消任务"""
        self._cancelled = True
        self.requestInterruption()

class TaskManager(QObject):
    """任务管理器：管理多个工作线程"""

    # 信号定义
    all_tasks_completed = pyqtSignal()
    statistics_updated = pyqtSignal(dict)

    def __init__(self, max_workers: int = 3):
        super().__init__()
        self.max_workers = max_workers
        self.task_queue = queue.PriorityQueue()
        self.active_workers: Dict[int, WorkerThread] = {}
        self.pending_tasks: Dict[int, Task] = {}
        self.completed_tasks: Dict[int, Task] = {}
        self.next_task_id = 1

    def add_task(self, name: str, duration: float, priority: int = 1) -> int:
        """添加任务到队列"""
        task = Task(
            id=self.next_task_id,
            name=name,
            duration=duration,
            priority=priority
        )

        self.pending_tasks[task.id] = task
        # 使用负数优先级，因为PriorityQueue是最小堆
        self.task_queue.put((-priority, task.id, task))
        self.next_task_id += 1

        # 尝试启动任务
        self.try_start_tasks()

        return task.id

    def try_start_tasks(self):
        """尝试启动等待中的任务"""
        while (len(self.active_workers) < self.max_workers and
               not self.task_queue.empty()):

            try:
                priority, task_id, task = self.task_queue.get_nowait()
                if task_id in self.pending_tasks:
                    self.start_task(task)
            except queue.Empty:
                break

    def start_task(self, task: Task):
        """启动单个任务"""
        worker = WorkerThread(task)

        # 连接信号
        worker.task_started.connect(self.on_task_started)
        worker.task_progress.connect(self.on_task_progress)
        worker.task_completed.connect(self.on_task_completed)
        worker.task_failed.connect(self.on_task_failed)
        worker.task_cancelled.connect(self.on_task_cancelled)
        worker.finished.connect(self.on_worker_finished)

        self.active_workers[task.id] = worker
        worker.start()

    def cancel_task(self, task_id: int):
        """取消任务"""
        if task_id in self.active_workers:
            self.active_workers[task_id].cancel()
        elif task_id in self.pending_tasks:
            self.pending_tasks[task_id].status = TaskStatus.CANCELLED
            del self.pending_tasks[task_id]

    def on_task_started(self, task_id: int):
        """任务开始处理"""
        if task_id in self.pending_tasks:
            task = self.pending_tasks.pop(task_id)
            self.active_workers[task_id].task = task

    def on_task_progress(self, task_id: int, progress: int):
        """任务进度更新"""
        if task_id in self.active_workers:
            self.active_workers[task_id].task.progress = progress

    def on_task_completed(self, task_id: int, result: str):
        """任务完成"""
        if task_id in self.active_workers:
            task = self.active_workers[task_id].task
            self.completed_tasks[task_id] = task

    def on_task_failed(self, task_id: int, error: str):
        """任务失败"""
        if task_id in self.active_workers:
            task = self.active_workers[task_id].task
            task.error_message = error
            self.completed_tasks[task_id] = task

    def on_task_cancelled(self, task_id: int):
        """任务取消"""
        if task_id in self.active_workers:
            task = self.active_workers[task_id].task
            self.completed_tasks[task_id] = task

    def on_worker_finished(self):
        """工作线程结束"""
        # 清理完成的工作线程
        finished_workers = [
            task_id for task_id, worker in self.active_workers.items()
            if not worker.isRunning()
        ]

        for task_id in finished_workers:
            del self.active_workers[task_id]

        # 尝试启动更多任务
        self.try_start_tasks()

        # 更新统计信息
        self.update_statistics()

        # 检查是否所有任务都完成了
        if not self.active_workers and self.task_queue.empty():
            self.all_tasks_completed.emit()

    def get_all_tasks(self) -> List[Task]:
        """获取所有任务状态"""
        all_tasks = []

        # 添加等待中的任务
        all_tasks.extend(self.pending_tasks.values())

        # 添加活跃任务
        all_tasks.extend([worker.task for worker in self.active_workers.values()])

        # 添加已完成任务
        all_tasks.extend(self.completed_tasks.values())

        # 按优先级和ID排序
        all_tasks.sort(key=lambda t: (-t.priority, t.id))

        return all_tasks

    def update_statistics(self):
        """更新统计信息"""
        all_tasks = self.get_all_tasks()
        stats = {
            TaskStatus.PENDING: 0,
            TaskStatus.RUNNING: 0,
            TaskStatus.COMPLETED: 0,
            TaskStatus.FAILED: 0,
            TaskStatus.CANCELLED: 0
        }

        for task in all_tasks:
            stats[task.status] += 1

        self.statistics_updated.emit(stats)

class TaskManagerGUI(QWidget):
    """任务管理器GUI"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("多线程任务管理系统")
        self.setGeometry(100, 100, 900, 700)

        # 任务管理器
        self.task_manager = TaskManager(max_workers=3)

        # 设置GUI
        self.setup_ui()
        self.setup_connections()

        # 定时器更新显示
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(100)  # 每100ms更新一次

    def setup_ui(self):
        """设置用户界面"""
        layout = QVBoxLayout()

        # 控制面板
        control_panel = self.create_control_panel()
        layout.addWidget(control_panel)

        # 任务列表
        self.task_list = QListWidget()
        layout.addWidget(QLabel("任务列表:"))
        layout.addWidget(self.task_list)

        # 统计信息
        self.stats_label = QLabel("统计: 等待:0 运行:0 完成:0 失败:0 取消:0")
        layout.addWidget(self.stats_label)

        # 日志输出
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        layout.addWidget(QLabel("执行日志:"))
        layout.addWidget(self.log_text)

        self.setLayout(layout)

    def create_control_panel(self):
        """创建控制面板"""
        panel = QWidget()
        layout = QHBoxLayout()

        # 任务配置
        layout.addWidget(QLabel("任务名称:"))
        self.name_input = QLineEdit(f"任务-{int(time.time())}")
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("时长(秒):"))
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(1, 10)
        self.duration_spin.setValue(3)
        layout.addWidget(self.duration_spin)

        layout.addWidget(QLabel("优先级:"))
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["1-低", "2-中", "3-高"])
        layout.addWidget(self.priority_combo)

        # 按钮
        self.add_button = QPushButton("添加任务")
        self.cancel_selected_button = QPushButton("取消选中")
        self.clear_completed_button = QPushButton("清理完成")
        self.batch_add_button = QPushButton("批量添加")

        layout.addWidget(self.add_button)
        layout.addWidget(self.cancel_selected_button)
        layout.addWidget(self.clear_completed_button)
        layout.addWidget(self.batch_add_button)

        panel.setLayout(layout)
        return panel

    def setup_connections(self):
        """建立信号连接"""
        self.add_button.clicked.connect(self.add_task)
        self.cancel_selected_button.clicked.connect(self.cancel_selected_task)
        self.clear_completed_button.clicked.connect(self.clear_completed_tasks)
        self.batch_add_button.clicked.connect(self.batch_add_tasks)

        self.task_manager.all_tasks_completed.connect(self.on_all_tasks_completed)
        self.task_manager.statistics_updated.connect(self.update_statistics)

    def add_task(self):
        """添加新任务"""
        name = self.name_input.text()
        duration = self.duration_spin.value()
        priority = self.priority_combo.currentIndex() + 1

        task_id = self.task_manager.add_task(name, duration, priority)
        self.log_text.append(f"添加任务: {name} (ID: {task_id}, 优先级: {priority})")

        # 更新输入框
        self.name_input.setText(f"任务-{int(time.time())}")

    def batch_add_tasks(self):
        """批量添加任务"""
        for i in range(5):
            name = f"批量任务-{i+1}"
            duration = random.randint(1, 8)
            priority = random.randint(1, 3)
            task_id = self.task_manager.add_task(name, duration, priority)
            self.log_text.append(f"批量添加: {name} (ID: {task_id})")

    def cancel_selected_task(self):
        """取消选中的任务"""
        current_item = self.task_list.currentItem()
        if current_item:
            task_id = int(current_item.data(1))  # 获取任务ID
            self.task_manager.cancel_task(task_id)
            self.log_text.append(f"取消任务: ID {task_id}")

    def clear_completed_tasks(self):
        """清理已完成的任务"""
        completed_count = len([t for t in self.task_manager.completed_tasks.values()
                               if t.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]])
        self.task_manager.completed_tasks.clear()
        self.log_text.append(f"清理了 {completed_count} 个已完成的任务")

    def update_display(self):
        """更新显示"""
        # 更新任务列表
        self.task_list.clear()

        for task in self.task_manager.get_all_tasks():
            status_text = f"[{task.status.value}]"
            progress_text = f"({task.progress}%)" if task.status == TaskStatus.RUNNING else ""
            error_text = f" - {task.error_message}" if task.error_message else ""

            item_text = f"{status_text} {task.name} {progress_text}{error_text}"
            item = self.task_list.addItem(item_text)
            item.setData(1, task.id)  # 存储任务ID

            # 根据状态设置颜色
            if task.status == TaskStatus.RUNNING:
                item.setStyleSheet("color: blue; font-weight: bold;")
            elif task.status == TaskStatus.COMPLETED:
                item.setStyleSheet("color: green;")
            elif task.status == TaskStatus.FAILED:
                item.setStyleSheet("color: red;")
            elif task.status == TaskStatus.CANCELLED:
                item.setStyleSheet("color: gray;")
            else:  # PENDING
                item.setStyleSheet("color: black;")

    def update_statistics(self, stats):
        """更新统计信息"""
        self.stats_label.setText(
            f"统计: 等待:{stats[TaskStatus.PENDING]} "
            f"运行:{stats[TaskStatus.RUNNING]} "
            f"完成:{stats[TaskStatus.COMPLETED]} "
            f"失败:{stats[TaskStatus.FAILED]} "
            f"取消:{stats[TaskStatus.CANCELLED]}"
        )

    def on_all_tasks_completed(self):
        """所有任务完成"""
        self.log_text.append("🎉 所有任务已完成！")

def main():
    """主函数"""
    print("=== 多线程任务管理系统演示 ===")
    print("这个程序演示了一个完整的多线程任务管理系统")
    print("包含任务队列、优先级管理、进度监控等功能\n")

    app = QApplication(sys.argv)
    window = TaskManagerGUI()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 设置任务参数（名称、时长、优先级）")
    print("2. 点击'添加任务'或'批量添加'创建任务")
    print("3. 观察任务执行状态和进度")
    print("4. 可以取消正在运行的任务")
    print("5. 清理已完成的任务")
    print("6. 关闭窗口退出程序\n")

    print("=== 程序已启动 ===\n")

    try:
        result = app.exec_()
        print(f"\n=== 程序正常退出，退出码: {result} ===")
        return result
    except KeyboardInterrupt:
        print("\n=== 程序被用户中断 ===")
        return 1
    except Exception as e:
        print(f"\n=== 程序异常退出: {e} ===")
        return 1

if __name__ == "__main__":
    sys.exit(main())