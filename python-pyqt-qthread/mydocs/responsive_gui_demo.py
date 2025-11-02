#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt QThread 响应式 GUI 演示程序
演示如何使用 QThread 解决 GUI 冻结问题

这是一个专门用于演示解决方案的独立程序。
通过这个程序，你可以看到使用 QThread 后，即使在执行
长时间任务时，GUI 仍然保持响应，用户可以正常交互。

运行这个程序后，点击"开始长时间任务"按钮，
你会看到任务在后台执行，但界面依然可以正常操作。

学习目标：
1. 理解 QThread 的基本概念
2. 掌握信号槽通信机制
3. 学会工作线程的生命周期管理
4. 体验响应式 GUI 的优势

作者：Claude AI
创建时间：2025-10-28
版本：独立演示版本
"""

import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QLabel, QPushButton, QTextEdit,
                            QGroupBox, QProgressBar)
from PyQt5.QtCore import QThread, pyqtSignal, QObject, Qt, QTimer
from PyQt5.QtGui import QFont, QTextCursor


class Worker(QObject):
    """工作线程类 - 在独立线程中执行长时间任务"""

    # 定义信号 - 用于与主线程通信
    finished = pyqtSignal()          # 任务完成信号
    progress = pyqtSignal(int)        # 进度更新信号 (0-100)
    status_update = pyqtSignal(str)   # 状态更新信号
    log_message = pyqtSignal(str)     # 日志消息信号

    def __init__(self):
        super().__init__()
        self._is_running = True
        self._task_name = "长时间任务"

    def set_task_name(self, name):
        """设置任务名称"""
        self._task_name = name

    def run_long_task(self):
        """执行长时间任务 - 在工作线程中运行"""
        self.status_update.emit("🚀 开始执行长时间任务...")
        self.log_message(f"工作线程启动，开始执行 {self._task_name}")

        # 模拟一个需要5秒才能完成的复杂任务
        # 在实际应用中，这可能是：
        # - 文件下载
        # - 数据库查询
        # - 图像处理
        # - 网络请求
        # - 复杂计算
        for i in range(5):
            # 检查是否需要停止任务
            if not self._is_running:
                break

            # 模拟耗时操作 (1秒)
            time.sleep(1)

            # 计算进度 (20%, 40%, 60%, 80%, 100%)
            progress_value = (i + 1) * 20

            # 通过信号发送进度更新
            self.progress.emit(progress_value)

            # 通过信号发送状态更新
            self.status_update.emit(f"任务进度: {progress_value}%")

            # 通过信号发送日志消息
            self.log_message(f"📊 任务进度更新: {progress_value}%")

        # 任务完成处理
        if self._is_running:
            self.status_update.emit("✅ 任务完成！")
            self.log_message("🎉 长时间任务执行完成！")
        else:
            self.status_update.emit("⚠️ 任务被取消")
            self.log_message("🛑 任务被用户取消")

        # 发送任务完成信号
        self.finished.emit()

    def stop(self):
        """停止任务执行"""
        self._is_running = False
        self.log_message("🛑 收到停止指令，正在终止任务...")


class ResponsiveWindow(QMainWindow):
    """响应式主窗口 - 使用 QThread 解决 GUI 冻结问题"""

    def __init__(self):
        super().__init__()

        # 窗口基本设置
        self.setWindowTitle("PyQt QThread 响应式 GUI 演示")
        self.setGeometry(100, 100, 800, 700)

        # 初始化变量
        self.click_count = 0
        self.thread = None
        self.worker = None
        self.task_count = 0

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # 设置字体
        font = QFont("Arial", 12)

        # ============ 解决方案说明区域 ============
        solution_group = QGroupBox("✅ 解决方案：使用 QThread")
        solution_layout = QVBoxLayout()
        solution_group.setLayout(solution_layout)
        solution_group.setStyleSheet("QGroupBox { font-weight: bold; color: #4caf50; }")

        # 说明文本
        info_text = QLabel(
            "这个程序演示了如何使用 PyQt 的 QThread 解决 GUI 冻结问题。\n\n"
            "通过将长时间运行的任务放在独立的工作线程中执行，\n"
            "主线程（GUI 线程）保持空闲，用户界面始终保持响应。\n\n"
            "关键技术：\n"
            "• QThread - 线程管理\n"
            "• pyqtSignal - 信号槽通信\n"
            "• moveToThread - 对象迁移"
        )
        info_text.setWordWrap(True)
        info_text.setFont(QFont("Arial", 11))
        info_text.setStyleSheet("color: #4caf50; padding: 10px;")
        solution_layout.addWidget(info_text)

        main_layout.addWidget(solution_group)

        # ============ 点击计数器区域 ============
        counter_group = QGroupBox("📊 点击计数器（测试 GUI 响应性）")
        counter_layout = QVBoxLayout()
        counter_group.setLayout(counter_layout)

        # 计数器显示
        self.counter_label = QLabel("点击次数: 0")
        self.counter_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.counter_label.setAlignment(Qt.AlignCenter)
        self.counter_label.setStyleSheet("color: #1976d2; padding: 10px;")
        counter_layout.addWidget(self.counter_label)

        # 点击按钮
        self.click_button = QPushButton("点击我测试响应性")
        self.click_button.setFont(font)
        self.click_button.setStyleSheet(
            "QPushButton { "
            "background-color: #4caf50; "
            "color: white; "
            "padding: 10px; "
            "border-radius: 5px; "
            "}"
            "QPushButton:hover { "
            "background-color: #45a049; "
            "}"
        )
        self.click_button.clicked.connect(self.count_clicks)
        counter_layout.addWidget(self.click_button)

        main_layout.addWidget(counter_group)

        # ============ 任务控制区域 ============
        task_group = QGroupBox("🎯 任务控制")
        task_layout = QVBoxLayout()
        task_group.setLayout(task_layout)

        # 任务状态标签
        self.status_label = QLabel("任务状态: 等待开始")
        self.status_label.setFont(font)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #ff9800; font-weight: bold;")
        task_layout.addWidget(self.status_label)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet(
            "QProgressBar { "
            "border: 2px solid #ccc; "
            "border-radius: 5px; "
            "text-align: center; "
            "}"
        )
        task_layout.addWidget(self.progress_bar)

        # 按钮布局
        button_layout = QHBoxLayout()

        # 开始任务按钮
        self.start_button = QPushButton("🚀 开始长时间任务")
        self.start_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.start_button.setStyleSheet(
            "QPushButton { "
            "background-color: #4caf50; "
            "color: white; "
            "padding: 10px; "
            "border-radius: 5px; "
            "}"
            "QPushButton:hover { "
            "background-color: #45a049; "
            "}"
            "QPushButton:disabled { "
            "background-color: #cccccc; "
            "color: #666666; "
            "}"
        )
        self.start_button.clicked.connect(self.start_long_task)
        button_layout.addWidget(self.start_button)

        # 取消任务按钮
        self.cancel_button = QPushButton("⛔ 取消任务")
        self.cancel_button.setFont(QFont("Arial", 12, QFont.Bold))
        self.cancel_button.setStyleSheet(
            "QPushButton { "
            "background-color: #f44336; "
            "color: white; "
            "padding: 10px; "
            "border-radius: 5px; "
            "}"
            "QPushButton:hover { "
            "background-color: #d32f2f; "
            "}"
            "QPushButton:disabled { "
            "background-color: #cccccc; "
            "color: #666666; "
            "}"
        )
        self.cancel_button.clicked.connect(self.cancel_task)
        self.cancel_button.setEnabled(False)
        button_layout.addWidget(self.cancel_button)

        task_layout.addLayout(button_layout)
        main_layout.addWidget(task_group)

        # ============ 线程状态区域 ============
        thread_group = QGroupBox("🧵 线程状态")
        thread_layout = QVBoxLayout()
        thread_group.setLayout(thread_layout)

        self.thread_status_label = QLabel("线程状态: 无活动线程")
        self.thread_status_label.setFont(font)
        self.thread_status_label.setStyleSheet("color: #757575;")
        thread_layout.addWidget(self.thread_status_label)

        main_layout.addWidget(thread_group)

        # ============ 统计信息区域 ============
        stats_group = QGroupBox("📈 统计信息")
        stats_layout = QVBoxLayout()
        stats_group.setLayout(stats_layout)

        self.stats_label = QLabel("任务完成次数: 0")
        self.stats_label.setFont(font)
        stats_layout.addWidget(self.stats_label)

        main_layout.addWidget(stats_group)

        # ============ 日志区域 ============
        log_group = QGroupBox("📝 操作日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)

        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setPlaceholderText("操作日志将显示在这里...")
        self.log_text.setFont(QFont("Courier", 10))
        log_layout.addWidget(self.log_text)

        main_layout.addWidget(log_group)

        # 初始化日志
        self.add_log_message("程序启动，QThread 响应式演示就绪")
        self.add_log_message("💡 提示：即使任务运行中，也可以点击其他按钮测试响应性")
        self.add_log_message("🎯 学习目标：理解 QThread 如何解决 GUI 冻结问题")

    def count_clicks(self):
        """计算点击次数 - 用于测试 GUI 响应性"""
        self.click_count += 1
        self.counter_label.setText(f"点击次数: {self.click_count}")

        # 根据点击次数给出不同的反馈
        if self.click_count == 1:
            self.add_log_message("✅ 第一次点击 - GUI 响应正常")
        elif self.click_count == 5:
            self.add_log_message("👍 5次点击 - GUI 依然响应迅速")
        elif self.click_count == 10:
            self.add_log_message("🎉 10次点击 - GUI 表现完美！")
        elif self.click_count % 20 == 0:
            self.add_log_message(f"🚀 {self.click_count}次点击 - QThread 让 GUI 响应如飞！")

        # 检查是否有任务在运行
        if self.thread and self.thread.isRunning():
            self.add_log_message("🔄 注意：任务正在后台运行，但 GUI 依然响应！")

    def start_long_task(self):
        """开始长时间任务"""
        self.task_count += 1
        self.add_log_message(f"🚀 启动第 {self.task_count} 个长时间任务...")

        # 禁用开始按钮，启用取消按钮
        self.start_button.setEnabled(False)
        self.cancel_button.setEnabled(True)

        # 更新界面状态
        self.status_label.setText("任务状态: 正在运行...")
        self.status_label.setStyleSheet("color: #ff9800; font-weight: bold;")
        self.progress_bar.setValue(0)

        # 创建工作线程和工作对象
        self.thread = QThread()
        self.worker = Worker()
        self.worker.set_task_name(f"任务 #{self.task_count}")

        # 将工作对象移动到新线程中
        # 这是关键步骤：worker.moveToThread(thread)
        self.worker.moveToThread(self.thread)

        # 连接信号和槽 - 线程间通信机制
        self.thread.started.connect(self.worker.run_long_task)
        self.worker.finished.connect(self.on_task_finished)
        self.worker.progress.connect(self.update_progress)
        self.worker.status_update.connect(self.update_status)
        self.worker.log_message.connect(self.add_log_message)

        # 更新线程状态
        self.thread_status_label.setText("线程状态: 🟢 活动中")
        self.thread_status_label.setStyleSheet("color: #4caf50;")

        # 启动工作线程
        self.thread.start()
        self.add_log_message("🧵 工作线程已启动，任务在后台执行")
        self.add_log_message("✅ GUI 保持响应，可以继续操作！")

    def cancel_task(self):
        """取消任务"""
        if self.worker:
            self.worker.stop()
            self.add_log_message("🛑 用户请求取消任务，正在停止工作线程...")

    def on_task_finished(self):
        """任务完成处理"""
        self.add_log_message("🎯 任务完成，开始清理工作线程...")

        # 清理线程和对象
        if self.thread:
            self.thread.quit()        # 退出线程的事件循环
            self.thread.wait()       # 等待线程结束
            self.thread.deleteLater()  # 删除线程对象
            self.thread = None

        if self.worker:
            self.worker.deleteLater()  # 删除工作对象
            self.worker = None

        # 恢复界面状态
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.status_label.setText("任务状态: 已完成")
        self.status_label.setStyleSheet("color: #4caf50; font-weight: bold;")

        # 更新线程状态
        self.thread_status_label.setText("线程状态: ⚪ 无活动线程")
        self.thread_status_label.setStyleSheet("color: #757575;")

        # 更新统计信息
        self.stats_label.setText(f"任务完成次数: {self.task_count}")

        self.add_log_message("🧹 工作线程清理完成，资源已释放")

        # 2秒后重置进度条
        QTimer.singleShot(2000, self.reset_progress)

    def update_progress(self, value):
        """更新进度显示"""
        self.progress_bar.setValue(value)

    def update_status(self, status):
        """更新状态显示"""
        self.status_label.setText(f"任务状态: {status}")

    def add_log_message(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_text.append(log_entry)

        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def reset_progress(self):
        """重置进度条"""
        self.progress_bar.setValue(0)
        self.status_label.setText("任务状态: 等待开始")
        self.status_label.setStyleSheet("color: #ff9800; font-weight: bold;")
        self.add_log_message("🔄 进度条已重置，可以开始新任务")

    def closeEvent(self, event):
        """窗口关闭事件处理"""
        self.add_log_message("👋 程序即将关闭")

        # 如果有线程在运行，先停止它
        if self.thread and self.thread.isRunning():
            self.add_log_message("⚠️ 检测到活动线程，正在安全关闭...")
            if self.worker:
                self.worker.stop()

            self.thread.quit()
            self.thread.wait()

        self.add_log_message(f"📊 总计完成任务数: {self.task_count}")
        self.add_log_message(f"📊 总计点击次数: {self.click_count}")

        if self.task_count == 0:
            self.add_log_message("💡 提示：你还没有体验 QThread 的威力呢！")
        else:
            self.add_log_message("🎓 希望你已经理解了 QThread 解决 GUI 冻结的原理！")

        event.accept()


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # 设置现代化的界面风格

    # 设置应用程序信息
    app.setApplicationName("PyQt QThread 响应式 GUI 演示")
    app.setApplicationVersion("1.0")

    # 创建窗口
    window = ResponsiveWindow()
    window.show()

    # 打印启动信息
    print("=" * 60)
    print("✅ PyQt QThread 响应式 GUI 演示程序")
    print("=" * 60)
    print("🎯 学习目标：理解 QThread 如何解决 GUI 冻结问题")
    print("💡 建议：")
    print("   1. 点击'开始长时间任务'按钮")
    print("   2. 在任务运行时，尝试点击'点击我测试响应性'按钮")
    print("   3. 观察 GUI 始终保持响应，体验多线程的优势")
    print("   4. 尝试取消任务，理解线程生命周期管理")
    print("=" * 60)
    print("程序启动成功！开始体验响应式 GUI...")

    # 运行应用程序
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()