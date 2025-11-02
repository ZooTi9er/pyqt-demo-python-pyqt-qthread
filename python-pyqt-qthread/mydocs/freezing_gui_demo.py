#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt GUI 冻结问题演示程序
演示在主线程中执行长时间任务会导致 GUI 冻结的问题

这是一个专门用于演示问题的独立程序。
通过这个程序，你可以清楚地看到 GUI 冻结的严重性，
以及为什么需要使用多线程来解决这个问题。

运行这个程序后，点击"点击我会冻结 GUI 5 秒"按钮，
你会看到整个界面变得无响应，无法点击其他按钮。

学习目标：
1. 理解什么是 GUI 冻结
2. 了解 GUI 冻结的危害
3. 体会为什么需要多线程解决方案

作者：Claude AI
创建时间：2025-10-28
版本：独立演示版本
"""

import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QLabel, QPushButton, QTextEdit,
                            QGroupBox, QProgressBar)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QTextCursor


class FreezingWindow(QMainWindow):
    """GUI 冻结演示窗口 - 在主线程中执行长时间任务"""

    def __init__(self):
        super().__init__()

        # 窗口基本设置
        self.setWindowTitle("PyQt GUI 冻结问题演示")
        self.setGeometry(100, 100, 700, 600)

        # 初始化变量
        self.click_count = 0
        self.freeze_count = 0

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

        # ============ 问题说明区域 ============
        problem_group = QGroupBox("🚨 问题说明：GUI 冻结")
        problem_layout = QVBoxLayout()
        problem_group.setLayout(problem_layout)
        problem_group.setStyleSheet("QGroupBox { font-weight: bold; color: #d32f2f; }")

        # 说明文本
        info_text = QLabel(
            "这个程序演示了 PyQt 中的一个严重问题：GUI 冻结。\n\n"
            "当你在主线程中执行长时间运行的任务时，\n"
            "整个应用程序会变得完全无响应，用户无法\n"
            "与界面进行任何交互，这是一个糟糕的用户体验。"
        )
        info_text.setWordWrap(True)
        info_text.setFont(QFont("Arial", 11))
        info_text.setStyleSheet("color: #d32f2f; padding: 10px;")
        problem_layout.addWidget(info_text)

        main_layout.addWidget(problem_group)

        # ============ 点击计数器区域 ============
        counter_group = QGroupBox("📊 点击计数器（用于测试响应性）")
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

        # ============ 问题演示区域 ============
        demo_group = QGroupBox("⚠️ 冻结问题演示")
        demo_layout = QVBoxLayout()
        demo_group.setLayout(demo_layout)
        demo_group.setStyleSheet("QGroupBox { font-weight: bold; color: #d32f2f; }")

        # 警告信息
        warning_label = QLabel("⚠️ 警告：点击下面的按钮会导致整个 GUI 冻结 5 秒！")
        warning_label.setAlignment(Qt.AlignCenter)
        warning_label.setStyleSheet(
            "color: #d32f2f; "
            "font-weight: bold; "
            "font-size: 14px; "
            "padding: 15px; "
            "background-color: #ffebee; "
            "border-radius: 5px;"
        )
        demo_layout.addWidget(warning_label)

        # 冻结按钮
        self.freeze_button = QPushButton("🚫 点击我会冻结 GUI 5 秒")
        self.freeze_button.setFont(QFont("Arial", 14, QFont.Bold))
        self.freeze_button.setStyleSheet(
            "QPushButton { "
            "background-color: #f44336; "
            "color: white; "
            "padding: 15px; "
            "border-radius: 5px; "
            "}"
            "QPushButton:hover { "
            "background-color: #d32f2f; "
            "}"
        )
        self.freeze_button.clicked.connect(self.freeze_gui)
        demo_layout.addWidget(self.freeze_button)

        # 进度条（用于显示冻结过程中的"进度"）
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
        demo_layout.addWidget(self.progress_bar)

        # 状态标签
        self.status_label = QLabel("状态: GUI 响应正常 ✅")
        self.status_label.setFont(font)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #4caf50; font-weight: bold;")
        demo_layout.addWidget(self.status_label)

        main_layout.addWidget(demo_group)

        # ============ 统计信息区域 ============
        stats_group = QGroupBox("📈 统计信息")
        stats_layout = QVBoxLayout()
        stats_group.setLayout(stats_layout)

        self.stats_label = QLabel("冻结次数: 0")
        self.stats_label.setFont(font)
        stats_layout.addWidget(self.stats_label)

        main_layout.addWidget(stats_group)

        # ============ 日志区域 ============
        log_group = QGroupBox("📝 操作日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)

        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(120)
        self.log_text.setPlaceholderText("操作日志将显示在这里...")
        self.log_text.setFont(QFont("Courier", 10))
        log_layout.addWidget(self.log_text)

        main_layout.addWidget(log_group)

        # 添加说明文本
        self.add_log_message("程序启动，GUI 冻结问题演示就绪")
        self.add_log_message("💡 提示：先点击'点击我测试响应性'按钮，再尝试冻结按钮")
        self.add_log_message("🎯 学习目标：理解为什么需要多线程编程")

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
            self.add_log_message(f"🚀 {self.click_count}次点击 - GUI 响应如飞！")

        # 如果在冻结过程中点击，会显示不同的信息
        if hasattr(self, '_is_freezing') and self._is_freezing:
            self.add_log_message("⚠️  注意：即使在冻结过程中，这个按钮也不会响应")

    def freeze_gui(self):
        """在主线程中执行长时间任务（会导致 GUI 冻结）"""

        # 更新状态
        self._is_freezing = True
        self.freeze_count += 1
        self.status_label.setText("状态: 🚫 GUI 已冻结，请等待 5 秒...")
        self.status_label.setStyleSheet("color: #d32f2f; font-weight: bold;")
        self.freeze_button.setEnabled(False)
        self.click_button.setEnabled(False)

        self.add_log_message(f"🚨 开始第 {self.freeze_count} 次冻结演示...")
        self.add_log_message("⏳ GUI 现在完全无响应，无法点击任何按钮")
        self.add_log_message("💔 这就是主线程执行长时间任务的后果！")

        # 更新统计信息
        self.stats_label.setText(f"冻结次数: {self.freeze_count}")

        # 尝试处理事件（但仍然会冻结）
        # 即使调用这个函数，GUI 仍然会冻结
        QApplication.processEvents()

        # 在主线程中执行长时间任务 - 这就是问题的根源！
        for i in range(5):
            # 模拟耗时的操作
            time.sleep(1)

            # 尝试更新界面（但在主线程中不会立即生效）
            progress_value = (i + 1) * 20
            self.progress_bar.setValue(progress_value)

            # 这些更新在 GUI 冻结期间不会显示
            self.status_label.setText(f"状态: 🚫 冻结中... {i+1}/5 秒")
            self.add_log_message(f"  第 {i+1} 秒：尝试更新界面，但用户看不到...")

        # 冻结结束，恢复界面
        self._is_freezing = False
        self.status_label.setText("状态: ✅ GUI 恢复响应")
        self.status_label.setStyleSheet("color: #4caf50; font-weight: bold;")
        self.freeze_button.setEnabled(True)
        self.click_button.setEnabled(True)
        self.progress_bar.setValue(100)

        self.add_log_message("✅ GUI 冻结结束，现在可以正常交互了")
        self.add_log_message("🤔 思考：如果这是一个真实的文件下载操作，用户会怎么想？")

        # 2秒后重置进度条
        QTimer.singleShot(2000, self.reset_progress)

    def reset_progress(self):
        """重置进度条"""
        self.progress_bar.setValue(0)
        self.add_log_message("🔄 进度条已重置，可以再次测试")

    def add_log_message(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_text.append(log_entry)

        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

        # 在 GUI 正常状态时立即显示
        if not hasattr(self, '_is_freezing') or not self._is_freezing:
            QApplication.processEvents()

    def closeEvent(self, event):
        """窗口关闭事件处理"""
        self.add_log_message("👋 程序即将关闭")
        self.add_log_message(f"📊 总计冻结次数: {self.freeze_count}")
        self.add_log_message(f"📊 总计点击次数: {self.click_count}")

        if self.freeze_count == 0:
            self.add_log_message("💡 提示：你还没有体验 GUI 冻结问题呢！")
        else:
            self.add_log_message("🎓 希望你已经理解了 GUI 冻结问题的严重性！")

        event.accept()


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # 设置现代化的界面风格

    # 设置应用程序信息
    app.setApplicationName("PyQt GUI 冻结问题演示")
    app.setApplicationVersion("1.0")

    # 创建窗口
    window = FreezingWindow()
    window.show()

    # 打印启动信息
    print("=" * 60)
    print("🚨 PyQt GUI 冻结问题演示程序")
    print("=" * 60)
    print("🎯 学习目标：理解为什么需要多线程编程")
    print("💡 建议：")
    print("   1. 先点击'点击我测试响应性'按钮，体验正常的 GUI")
    print("   2. 然后点击'点击我会冻结 GUI 5 秒'按钮")
    print("   3. 观察两个按钮的差异，理解 GUI 冻结问题")
    print("   4. 思考：如果这是一个真实的应用，用户会怎么想？")
    print("=" * 60)
    print("程序启动成功！开始体验 GUI 冻结问题...")

    # 运行应用程序
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()