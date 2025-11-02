#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt QThreadPool 和 QRunnable 示例
演示如何使用线程池管理多个并发任务

这个示例展示了：
1. 如何创建可重用的 Runnable 任务
2. 如何使用全局线程池
3. 如何管理多个并发任务
4. 任务队列和资源管理

作者：Claude AI
创建时间：2025-10-28
"""

import sys
import time
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QLabel, QPushButton, QTextEdit,
                            QProgressBar, QGroupBox, QGridLayout, QSpinBox)
from PyQt5.QtCore import QThreadPool, QRunnable, pyqtSignal, QObject, Qt
from PyQt5.QtGui import QFont, QTextCursor

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)


class DownloadTask(QRunnable):
    """下载任务类 - 模拟文件下载"""

    def __init__(self, task_id, file_name, file_size):
        super().__init__()
        self.task_id = task_id
        self.file_name = file_name
        self.file_size = file_size
        self.signals = TaskSignals()
        self._is_running = True

    def run(self):
        """执行下载任务"""
        logging.info(f"开始下载任务 {self.task_id}: {self.file_name}")
        self.signals.started.emit(self.task_id)

        try:
            # 模拟下载过程
            downloaded = 0
            chunk_size = self.file_size // 10  # 分成10个块

            while downloaded < self.file_size and self._is_running:
                time.sleep(0.5)  # 模拟下载时间
                downloaded += chunk_size
                if downloaded > self.file_size:
                    downloaded = self.file_size

                progress = int((downloaded / self.file_size) * 100)
                self.signals.progress.emit(self.task_id, progress)

            if self._is_running:
                logging.info(f"下载任务 {self.task_id} 完成")
                self.signals.finished.emit(self.task_id, True, "下载成功")
            else:
                logging.info(f"下载任务 {self.task_id} 被取消")
                self.signals.finished.emit(self.task_id, False, "任务被取消")

        except Exception as e:
            logging.error(f"下载任务 {self.task_id} 失败: {e}")
            self.signals.finished.emit(self.task_id, False, f"下载失败: {str(e)}")

    def stop(self):
        """停止任务"""
        self._is_running = False


class TaskSignals(QObject):
    """任务信号类 - 用于线程间通信"""

    started = pyqtSignal(int)  # 任务开始
    progress = pyqtSignal(int, int)  # 进度更新 (task_id, progress)
    finished = pyqtSignal(int, bool, str)  # 任务完成 (task_id, success, message)


class ImageProcessingTask(QRunnable):
    """图像处理任务类 - 模拟 CPU 密集型任务"""

    def __init__(self, task_id, image_name, processing_type):
        super().__init__()
        self.task_id = task_id
        self.image_name = image_name
        self.processing_type = processing_type
        self.signals = TaskSignals()

    def run(self):
        """执行图像处理任务"""
        logging.info(f"开始处理图像 {self.task_id}: {self.image_name}")
        self.signals.started.emit(self.task_id)

        try:
            # 模拟不同的图像处理操作
            processing_times = {
                "resize": 2,
                "filter": 3,
                "enhance": 4,
                "convert": 1
            }

            process_time = processing_times.get(self.processing_type, 2)

            # 模拟处理过程
            for i in range(process_time * 2):
                time.sleep(0.5)
                progress = int(((i + 1) / (process_time * 2)) * 100)
                self.signals.progress.emit(self.task_id, progress)

            logging.info(f"图像处理任务 {self.task_id} 完成")
            self.signals.finished.emit(self.task_id, True,
                                     f"{self.image_name} {self.processing_type} 处理完成")

        except Exception as e:
            logging.error(f"图像处理任务 {self.task_id} 失败: {e}")
            self.signals.finished.emit(self.task_id, False, f"处理失败: {str(e)}")


class ThreadPoolWindow(QMainWindow):
    """线程池示例主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt QThreadPool 线程池示例")
        self.setGeometry(100, 100, 900, 700)

        # 初始化变量
        self.thread_pool = QThreadPool.globalInstance()
        self.active_tasks = {}  # 活跃任务字典
        self.task_counter = 0
        self.download_counter = 0
        self.image_counter = 0

        # 设置界面
        self.setup_ui()
        self.log_message("应用程序启动")
        self.update_thread_info()

    def setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # 设置字体
        font = QFont("Arial", 10)

        # 标题
        title_label = QLabel("PyQt QThreadPool 线程池管理示例")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 线程池信息
        info_layout = QHBoxLayout()
        self.thread_info_label = QLabel("线程池信息: 加载中...")
        self.thread_info_label.setFont(font)
        info_layout.addWidget(self.thread_info_label)

        self.max_threads_spin = QSpinBox()
        self.max_threads_spin.setRange(1, 32)
        self.max_threads_spin.setValue(self.thread_pool.maxThreadCount())
        self.max_threads_spin.setPrefix("最大线程数: ")
        self.max_threads_spin.valueChanged.connect(self.update_max_threads)
        info_layout.addWidget(self.max_threads_spin)

        info_layout.addStretch()
        main_layout.addLayout(info_layout)

        # 下载任务组
        download_group = QGroupBox("下载任务管理")
        download_layout = QVBoxLayout()
        download_group.setLayout(download_layout)

        # 下载控制
        download_control_layout = QHBoxLayout()

        self.download_count_spin = QSpinBox()
        self.download_count_spin.setRange(1, 10)
        self.download_count_spin.setValue(3)
        self.download_count_spin.setPrefix("任务数量: ")
        download_control_layout.addWidget(self.download_count_spin)

        self.start_download_button = QPushButton("开始下载任务")
        self.start_download_button.clicked.connect(self.start_download_tasks)
        download_control_layout.addWidget(self.start_download_button)

        self.clear_download_button = QPushButton("清理下载任务")
        self.clear_download_button.clicked.connect(self.clear_download_tasks)
        download_control_layout.addWidget(self.clear_download_button)

        download_layout.addLayout(download_control_layout)

        # 下载任务显示区域
        self.download_progress_layout = QGridLayout()
        download_layout.addLayout(self.download_progress_layout)

        main_layout.addWidget(download_group)

        # 图像处理任务组
        image_group = QGroupBox("图像处理任务管理")
        image_layout = QVBoxLayout()
        image_group.setLayout(image_layout)

        # 图像处理控制
        image_control_layout = QHBoxLayout()

        self.image_count_spin = QSpinBox()
        self.image_count_spin.setRange(1, 8)
        self.image_count_spin.setValue(2)
        self.image_count_spin.setPrefix("任务数量: ")
        image_control_layout.addWidget(self.image_count_spin)

        self.start_image_button = QPushButton("开始图像处理")
        self.start_image_button.clicked.connect(self.start_image_tasks)
        image_control_layout.addWidget(self.start_image_button)

        self.clear_image_button = QPushButton("清理图像任务")
        self.clear_image_button.clicked.connect(self.clear_image_tasks)
        image_control_layout.addWidget(self.clear_image_button)

        image_layout.addLayout(image_control_layout)

        # 图像处理任务显示区域
        self.image_progress_layout = QGridLayout()
        image_layout.addLayout(self.image_progress_layout)

        main_layout.addWidget(image_group)

        # 全局控制
        global_control_layout = QHBoxLayout()

        self.clear_all_button = QPushButton("清理所有任务")
        self.clear_all_button.clicked.connect(self.clear_all_tasks)
        self.clear_all_button.setStyleSheet("background-color: #ffcccc;")
        global_control_layout.addWidget(self.clear_all_button)

        self.refresh_info_button = QPushButton("刷新线程信息")
        self.refresh_info_button.clicked.connect(self.update_thread_info)
        global_control_layout.addWidget(self.refresh_info_button)

        global_control_layout.addStretch()
        main_layout.addLayout(global_control_layout)

        # 日志区域
        log_group = QGroupBox("任务日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)

        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(200)
        self.log_text.setPlaceholderText("任务日志将显示在这里...")
        log_layout.addWidget(self.log_text)

        main_layout.addWidget(log_group)

    def update_thread_info(self):
        """更新线程池信息"""
        max_threads = self.thread_pool.maxThreadCount()
        active_threads = self.thread_pool.activeThreadCount()
        self.thread_info_label.setText(
            f"线程池信息: 最大 {max_threads} 线程，当前活跃 {active_threads} 线程"
        )

    def update_max_threads(self, value):
        """更新最大线程数"""
        self.thread_pool.setMaxThreadCount(value)
        self.log_message(f"设置最大线程数为: {value}")
        self.update_thread_info()

    def start_download_tasks(self):
        """开始下载任务"""
        task_count = self.download_count_spin.value()
        self.log_message(f"开始创建 {task_count} 个下载任务")

        # 模拟不同的文件
        file_types = [
            ("文档.pdf", 10),
            ("图片.jpg", 5),
            ("视频.mp4", 20),
            ("压缩包.zip", 15),
            ("软件.exe", 8)
        ]

        for i in range(task_count):
            self.task_counter += 1
            self.download_counter += 1

            file_name, file_size = file_types[i % len(file_types)]
            task = DownloadTask(self.task_counter, f"文件{self.download_counter}_{file_name}", file_size)

            # 连接信号
            task.signals.started.connect(self.on_task_started)
            task.signals.progress.connect(self.on_task_progress)
            task.signals.finished.connect(self.on_download_finished)

            # 创建进度显示
            progress_widget = self.create_progress_widget(self.task_counter, f"下载: {file_name}")
            self.active_tasks[self.task_counter] = {
                'task': task,
                'widget': progress_widget,
                'type': 'download'
            }

            # 添加到线程池
            self.thread_pool.start(task)

        self.update_thread_info()

    def start_image_tasks(self):
        """开始图像处理任务"""
        task_count = self.image_count_spin.value()
        self.log_message(f"开始创建 {task_count} 个图像处理任务")

        # 模拟不同的图像处理类型
        processing_types = ["resize", "filter", "enhance", "convert"]
        image_names = ["风景.jpg", "人物.png", "建筑.bmp", "动物.gif"]

        for i in range(task_count):
            self.task_counter += 1
            self.image_counter += 1

            image_name = image_names[i % len(image_names)]
            processing_type = processing_types[i % len(processing_types)]

            task = ImageProcessingTask(self.task_counter,
                                     f"图像{self.image_counter}_{image_name}",
                                     processing_type)

            # 连接信号
            task.signals.started.connect(self.on_task_started)
            task.signals.progress.connect(self.on_task_progress)
            task.signals.finished.connect(self.on_image_finished)

            # 创建进度显示
            progress_widget = self.create_progress_widget(
                self.task_counter,
                f"处理: {image_name} ({processing_type})"
            )
            self.active_tasks[self.task_counter] = {
                'task': task,
                'widget': progress_widget,
                'type': 'image'
            }

            # 添加到线程池
            self.thread_pool.start(task)

        self.update_thread_info()

    def create_progress_widget(self, task_id, task_name):
        """创建进度显示组件"""
        if task_id <= len(self.download_progress_layout.children()) // 3:  # 大概判断是下载任务
            layout = self.download_progress_layout
        else:
            layout = self.image_progress_layout

        row = len([item for item in layout.children() if hasattr(item, 'task_id')]) // 3

        # 任务名称标签
        name_label = QLabel(task_name)
        name_label.setMinimumWidth(200)
        layout.addWidget(name_label, row, 0)

        # 进度条
        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(0)
        progress_bar.setMinimumWidth(200)
        layout.addWidget(progress_bar, row, 1)

        # 状态标签
        status_label = QLabel("等待中")
        status_label.setMinimumWidth(100)
        layout.addWidget(status_label, row, 2)

        # 存储引用以便后续更新
        progress_bar.task_id = task_id
        name_label.task_id = task_id
        status_label.task_id = task_id

        return {
            'name_label': name_label,
            'progress_bar': progress_bar,
            'status_label': status_label
        }

    def on_task_started(self, task_id):
        """任务开始处理"""
        self.log_message(f"任务 {task_id} 开始执行")
        if task_id in self.active_tasks:
            widget = self.active_tasks[task_id]['widget']
            widget['status_label'].setText("执行中")
        self.update_thread_info()

    def on_task_progress(self, task_id, progress):
        """任务进度更新"""
        if task_id in self.active_tasks:
            widget = self.active_tasks[task_id]['widget']
            widget['progress_bar'].setValue(progress)

    def on_download_finished(self, task_id, success, message):
        """下载任务完成"""
        self.on_task_finished(task_id, success, message, "download")

    def on_image_finished(self, task_id, success, message):
        """图像处理任务完成"""
        self.on_task_finished(task_id, success, message, "image")

    def on_task_finished(self, task_id, success, message, task_type):
        """任务完成通用处理"""
        self.log_message(f"任务 {task_id} {'完成' if success else '失败'}: {message}")

        if task_id in self.active_tasks:
            widget = self.active_tasks[task_id]['widget']
            if success:
                widget['progress_bar'].setValue(100)
                widget['status_label'].setText("完成")
                widget['status_label'].setStyleSheet("color: green;")
            else:
                widget['status_label'].setText("失败")
                widget['status_label'].setStyleSheet("color: red;")

        self.update_thread_info()

    def clear_download_tasks(self):
        """清理下载任务"""
        tasks_to_remove = [
            task_id for task_id, info in self.active_tasks.items()
            if info['type'] == 'download'
        ]

        for task_id in tasks_to_remove:
            self.remove_task_widget(task_id)
            del self.active_tasks[task_id]

        self.log_message(f"清理了 {len(tasks_to_remove)} 个下载任务")

    def clear_image_tasks(self):
        """清理图像处理任务"""
        tasks_to_remove = [
            task_id for task_id, info in self.active_tasks.items()
            if info['type'] == 'image'
        ]

        for task_id in tasks_to_remove:
            self.remove_task_widget(task_id)
            del self.active_tasks[task_id]

        self.log_message(f"清理了 {len(tasks_to_remove)} 个图像处理任务")

    def clear_all_tasks(self):
        """清理所有任务"""
        count = len(self.active_tasks)

        # 清理所有界面组件
        self.clear_layout(self.download_progress_layout)
        self.clear_layout(self.image_progress_layout)

        # 清空任务字典
        self.active_tasks.clear()

        self.log_message(f"清理了所有 {count} 个任务")

    def clear_layout(self, layout):
        """清理布局中的所有组件"""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def remove_task_widget(self, task_id):
        """移除任务组件"""
        if task_id in self.active_tasks:
            widget = self.active_tasks[task_id]['widget']

            # 移除组件
            widget['name_label'].deleteLater()
            widget['progress_bar'].deleteLater()
            widget['status_label'].deleteLater()

    def log_message(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_text.append(log_entry)

        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭事件"""
        self.log_message("应用程序正在关闭...")
        self.thread_pool.clear()  # 清理待执行任务
        event.accept()


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = ThreadPoolWindow()
    window.show()

    print("QThreadPool 示例启动成功！")
    print("尝试同时启动多个任务，观察线程池如何管理并发执行。")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()