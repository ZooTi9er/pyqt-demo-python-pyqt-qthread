#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt QThread 基础示例
演示如何使用 QThread 避免 GUI 冻结问题

这个示例包含两个版本：
1. 冻结版本 - 在主线程中执行长时间任务
2. 响应式版本 - 使用 QThread 执行长时间任务

作者：Claude AI
创建时间：2025-10-28
"""

import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QLabel, QPushButton, QTextEdit)
from PyQt5.QtCore import QThread, pyqtSignal, QObject, Qt
from PyQt5.QtGui import QFont


class Worker(QObject):
    """工作线程类，执行长时间任务"""

    # 定义信号
    finished = pyqtSignal()
    progress = pyqtSignal(int)
    status_update = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._is_running = True

    def run_long_task(self):
        """执行长时间任务"""
        self.status_update.emit("开始执行长时间任务...")

        # 模拟一个需要5秒才能完成的任务
        for i in range(5):
            if not self._is_running:
                break

            time.sleep(1)  # 模拟耗时操作
            progress_value = (i + 1) * 20  # 20%, 40%, 60%, 80%, 100%
            self.progress.emit(progress_value)
            self.status_update.emit(f"任务进度: {progress_value}%")

        if self._is_running:
            self.status_update.emit("任务完成！")
        else:
            self.status_update.emit("任务被取消")

        self.finished.emit()

    def stop(self):
        """停止任务"""
        self._is_running = False


class ResponsiveWindow(QMainWindow):
    """响应式主窗口 - 使用 QThread"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt QThread 响应式示例")
        self.setGeometry(100, 100, 600, 400)

        # 初始化变量
        self.click_count = 0
        self.thread = None
        self.worker = None

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 创建布局
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 设置字体
        font = QFont("Arial", 12)

        # 标题标签
        title_label = QLabel("PyQt QThread 响应式示例")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # 说明标签
        info_label = QLabel("点击下面的按钮测试 GUI 响应性")
        info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_label)

        # 点击计数器
        self.counter_label = QLabel("点击次数: 0")
        self.counter_label.setFont(font)
        layout.addWidget(self.counter_label)

        # 点击按钮
        self.click_button = QPushButton("点击我！")
        self.click_button.setFont(font)
        self.click_button.clicked.connect(self.count_clicks)
        layout.addWidget(self.click_button)

        # 分隔线
        line_label = QLabel("-" * 50)
        line_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(line_label)

        # 任务状态标签
        self.status_label = QLabel("任务状态: 等待开始")
        self.status_label.setFont(font)
        layout.addWidget(self.status_label)

        # 进度标签
        self.progress_label = QLabel("任务进度: 0%")
        self.progress_label.setFont(font)
        layout.addWidget(self.progress_label)

        # 长时间任务按钮
        self.long_task_button = QPushButton("开始长时间任务")
        self.long_task_button.setFont(font)
        self.long_task_button.clicked.connect(self.start_long_task)
        layout.addWidget(self.long_task_button)

        # 取消任务按钮
        self.cancel_button = QPushButton("取消任务")
        self.cancel_button.setFont(font)
        self.cancel_button.clicked.connect(self.cancel_task)
        self.cancel_button.setEnabled(False)
        layout.addWidget(self.cancel_button)

        # 日志文本框
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setPlaceholderText("任务日志将显示在这里...")
        layout.addWidget(self.log_text)

    def count_clicks(self):
        """计算点击次数"""
        self.click_count += 1
        self.counter_label.setText(f"点击次数: {self.click_count}")
        self.log_message(f"用户点击了按钮 (第 {self.click_count} 次)")

    def start_long_task(self):
        """开始长时间任务"""
        self.log_message("开始启动长时间任务...")

        # 创建工作线程和工作对象
        self.thread = QThread()
        self.worker = Worker()
        self.worker.moveToThread(self.thread)

        # 连接信号和槽
        self.thread.started.connect(self.worker.run_long_task)
        self.worker.finished.connect(self.on_task_finished)
        self.worker.progress.connect(self.update_progress)
        self.worker.status_update.connect(self.update_status)

        # 更新界面状态
        self.long_task_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.status_label.setText("任务状态: 正在运行...")
        self.progress_label.setText("任务进度: 0%")

        # 启动线程
        self.thread.start()
        self.log_message("工作线程已启动")

    def cancel_task(self):
        """取消任务"""
        if self.worker:
            self.worker.stop()
            self.log_message("用户请求取消任务")

    def on_task_finished(self):
        """任务完成处理"""
        # 清理线程
        if self.thread:
            self.thread.quit()
            self.thread.wait()
            self.thread.deleteLater()
            self.thread = None

        if self.worker:
            self.worker.deleteLater()
            self.worker = None

        # 恢复界面状态
        self.long_task_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.status_label.setText("任务状态: 已完成")

        self.log_message("任务已完成，线程已清理")

    def update_progress(self, value):
        """更新进度显示"""
        self.progress_label.setText(f"任务进度: {value}%")
        self.log_message(f"进度更新: {value}%")

    def update_status(self, status):
        """更新状态显示"""
        self.status_label.setText(f"任务状态: {status}")

    def log_message(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        """窗口关闭事件处理"""
        if self.thread and self.thread.isRunning():
            self.log_message("正在关闭，等待任务完成...")
            self.worker.stop()
            self.thread.quit()
            self.thread.wait()
        event.accept()


class FreezingWindow(QMainWindow):
    """冻结窗口 - 在主线程中执行长时间任务（用于对比）"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt GUI 冻结示例（对比）")
        self.setGeometry(700, 100, 600, 400)

        self.click_count = 0
        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 设置字体
        font = QFont("Arial", 12)

        # 标题标签
        title_label = QLabel("GUI 冻结示例（不要点击这个按钮）")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: red;")
        layout.addWidget(title_label)

        # 警告标签
        warning_label = QLabel("⚠️ 警告：点击下面的按钮会导致 GUI 冻结 5 秒")
        warning_label.setAlignment(Qt.AlignCenter)
        warning_label.setStyleSheet("color: red; font-weight: bold;")
        layout.addWidget(warning_label)

        # 点击计数器
        self.counter_label = QLabel("点击次数: 0")
        self.counter_label.setFont(font)
        layout.addWidget(self.counter_label)

        # 点击按钮
        self.click_button = QPushButton("点击我！（仍然有效）")
        self.click_button.setFont(font)
        self.click_button.clicked.connect(self.count_clicks)
        layout.addWidget(self.click_button)

        # 长时间任务按钮（会导致冻结）
        self.freeze_button = QPushButton("⚠️ 点击我会冻结 GUI 5 秒")
        self.freeze_button.setFont(font)
        self.freeze_button.setStyleSheet("background-color: #ffcccc; color: red; font-weight: bold;")
        self.freeze_button.clicked.connect(self.freeze_gui)
        layout.addWidget(self.freeze_button)

        # 状态标签
        self.status_label = QLabel("状态: GUI 响应正常")
        self.status_label.setFont(font)
        layout.addWidget(self.status_label)

    def count_clicks(self):
        """计算点击次数"""
        self.click_count += 1
        self.counter_label.setText(f"点击次数: {self.click_count}")

    def freeze_gui(self):
        """在主线程中执行长时间任务（会导致 GUI 冻结）"""
        self.status_label.setText("状态: GUI 已冻结，请等待 5 秒...")
        QApplication.processEvents()  # 尝试处理事件，但仍然会冻结

        # 在主线程中执行长时间任务
        for i in range(5):
            time.sleep(1)  # 这会导致整个 GUI 冻结
            # 即使尝试更新界面，也不会立即生效
            self.status_label.setText(f"状态: 冻结中... {i+1}/5 秒")

        self.status_label.setText("状态: GUI 恢复响应")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # 设置现代化的界面风格

    # 创建响应式窗口
    responsive_window = ResponsiveWindow()
    responsive_window.show()

    # 创建冻结窗口用于对比
    freezing_window = FreezingWindow()
    freezing_window.show()

    print("程序启动成功！")
    print("左窗口：响应式示例（使用 QThread）")
    print("右窗口：冻结示例（主线程执行）")
    print("\n尝试同时在两个窗口中点击按钮，观察差异！")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()