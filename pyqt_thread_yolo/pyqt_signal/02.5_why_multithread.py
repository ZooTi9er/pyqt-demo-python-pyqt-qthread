#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第2.5课：为什么要多线程 - 体验GUI"冻结"问题
=============================================

这个程序让你亲身体验单线程程序的局限性，理解为什么需要多线程。

学习目标：
1. 体验GUI"冻结"是什么感觉
2. 理解为什么耗时任务会卡住界面
3. 明白多线程的必要性
4. 为学习多线程编程做好心理准备

核心比喻：餐厅后厨问题
- 单线程 = 一个厨师既要点单又要做饭又要端菜
- 结果 = 客人等得不耐烦，厨师忙得不可开交
- 解决方案 = 招聘助手（多线程）分工合作

这个程序会：
1. 创建一个正常的界面
2. 添加一个"模拟耗时任务"的按钮
3. 让你亲身体验界面被"冻结"的感觉
4. 对比正常操作和冻结状态的区别

运行这个程序后：
1. 先正常移动鼠标、点击按钮，感受流畅的界面
2. 然后点击"开始耗时任务"按钮
3. 在任务进行时，尝试移动鼠标、点击其他按钮
4. 体验"冻结"的感觉，理解为什么需要多线程

注意：这个程序故意设计了冻结问题，目的是让你体验单线程的局限性！
"""

import sys
import time
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QTextEdit, QProgressBar)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

class FreezingDemoWindow(QWidget):
    """GUI冻结演示窗口 - 模拟一个忙碌的厨师"""

    def __init__(self):
        super().__init__()

        # 设置窗口基本信息
        self.setWindowTitle("多线程必要性演示 - 体验GUI冻结")
        self.setGeometry(200, 200, 600, 500)

        # 状态变量
        self.is_busy = False

        # 创建界面组件
        self.create_widgets()

        # 设置布局
        self.setup_layout()

        print("🧪 GUI冻结演示程序启动！")
        print("💡 这个程序故意设计了一个问题，让你体验为什么需要多线程")
        print("=" * 60)

    def create_widgets(self):
        """创建界面组件"""

        # 标题标签
        self.title_label = QLabel("🎯 体验单线程程序的局限性")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFont(QFont("Arial", 14, QFont.Bold))

        # 说明标签
        self.info_label = QLabel("先正常操作界面，然后点击'开始耗时任务'体验冻结")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setWordWrap(True)

        # 测试按钮组
        self.test_button1 = QPushButton("🟢 正常按钮1 - 点我试试")
        self.test_button2 = QPushButton("🟢 正常按钮2 - 我也能点")
        self.test_button3 = QPushButton("🟢 正常按钮3 - 移动鼠标到我身上")

        # 分隔线
        self.separator_label = QLabel("-" * 40)
        self.separator_label.setAlignment(Qt.AlignCenter)

        # 问题演示按钮
        self.problem_button = QPushButton("⚠️ 开始耗时任务（会让界面冻结）")
        self.problem_button.setStyleSheet("QPushButton { background-color: #ff6b6b; color: white; font-weight: bold; }")

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # 状态显示
        self.status_label = QLabel("状态：界面正常，可以进行各种操作")
        self.status_label.setAlignment(Qt.AlignCenter)

        # 日志显示区域
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(200)
        self.log_text.setReadOnly(True)

        # 连接按钮事件
        self.setup_connections()

    def setup_connections(self):
        """设置按钮连接"""
        self.test_button1.clicked.connect(self.on_test_button1_clicked)
        self.test_button2.clicked.connect(self.on_test_button2_clicked)
        self.test_button3.clicked.connect(self.on_test_button3_clicked)
        self.problem_button.clicked.connect(self.on_start_long_task)

    def setup_layout(self):
        """设置布局"""
        layout = QVBoxLayout()

        layout.addWidget(self.title_label)
        layout.addWidget(self.info_label)
        layout.addWidget(self.separator_label)

        # 测试按钮布局
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.test_button1)
        button_layout.addWidget(self.test_button2)
        button_layout.addWidget(self.test_button3)

        layout.addLayout(button_layout)
        layout.addWidget(self.separator_label)

        layout.addWidget(self.problem_button)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)

        layout.addWidget(QLabel("📋 操作日志："))
        layout.addWidget(self.log_text)

        self.setLayout(layout)

    def on_test_button1_clicked(self):
        """正常按钮1点击事件"""
        if not self.is_busy:
            self.append_log("✅ 正常按钮1被点击 - 界面响应正常！")
            self.test_button1.setText("🟢 正常按钮1 - 点过啦！")
            # 2秒后恢复文字
            QTimer.singleShot(2000, lambda: self.test_button1.setText("🟢 正常按钮1 - 点我试试"))
        else:
            self.append_log("❌ 正常按钮1被点击 - 但界面已冻结，无法响应！")

    def on_test_button2_clicked(self):
        """正常按钮2点击事件"""
        if not self.is_busy:
            self.append_log("✅ 正常按钮2被点击 - 界面响应正常！")
            self.test_button2.setText("🟢 正常按钮2 - 我也响应了！")
            QTimer.singleShot(2000, lambda: self.test_button2.setText("🟢 正常按钮2 - 我也能点"))
        else:
            self.append_log("❌ 正常按钮2被点击 - 但界面已冻结，无法响应！")

    def on_test_button3_clicked(self):
        """正常按钮3点击事件"""
        if not self.is_busy:
            self.append_log("✅ 正常按钮3被点击 - 界面响应正常！")
            self.test_button3.setText("🟢 正常按钮3 - 鼠标移动正常！")
            QTimer.singleShot(2000, lambda: self.test_button3.setText("🟢 正常按钮3 - 移动鼠标到我身上"))
        else:
            self.append_log("❌ 正常按钮3被点击 - 但界面已冻结，无法响应！")

    def on_start_long_task(self):
        """
        开始耗时任务 - 这会导致界面冻结！

        这个方法故意使用了一个长时间的循环来模拟耗时操作，
        让你体验单线程程序的"冻结"问题。
        """
        if self.is_busy:
            return  # 防止重复点击

        self.is_busy = True
        self.append_log("⚠️ 开始执行耗时任务...")
        self.append_log("📍 注意：现在界面会开始冻结")
        self.append_log("📍 尝试移动鼠标、点击其他按钮，体验冻结感")
        self.status_label.setText("状态：界面已冻结 - 无法响应任何操作！")

        # 禁用按钮
        self.problem_button.setEnabled(False)
        self.test_button1.setEnabled(False)
        self.test_button2.setEnabled(False)
        self.test_button3.setEnabled(False)

        # 模拟耗时任务（故意使用同步阻塞方式）
        print("🔄 开始执行耗时任务...")
        total_steps = 10

        for i in range(total_steps + 1):
            # 更新进度条和状态
            progress = int((i / total_steps) * 100)
            self.progress_bar.setValue(progress)

            # 这里的问题是：time.sleep()会阻塞整个GUI线程
            # 导致界面无法刷新，无法响应用户操作
            time.sleep(0.5)  # 模拟耗时操作

            # 尝试更新状态显示（但实际上在任务完成前不会显示）
            if i < total_steps:
                self.append_log(f"   任务进度: {progress}% (但你现在看不到这个更新)")

        # 任务完成
        print("✅ 耗时任务完成")
        self.append_log("✅ 耗时任务完成！现在界面恢复正常")
        self.status_label.setText("状态：界面恢复正常，可以继续操作")

        # 重新启用按钮
        self.problem_button.setEnabled(True)
        self.test_button1.setEnabled(True)
        self.test_button2.setEnabled(True)
        self.test_button3.setEnabled(True)

        self.is_busy = False

        self.append_log("")
        self.append_log("💡 问题总结：")
        self.append_log("   1. 在单线程程序中，耗时任务会阻塞GUI")
        self.append_log("   2. 阻塞期间，界面无法刷新，无法响应用户操作")
        self.append_log("   3. 这就是'界面冻结'的原因")
        self.append_log("   4. 解决方案：使用多线程，让耗时任务在后台运行")

    def append_log(self, message):
        """添加日志信息"""
        current_time = time.strftime("%H:%M:%S")
        log_message = f"[{current_time}] {message}"
        self.log_text.append(log_message)

        # 打印到控制台
        print(log_message)

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("🚪 程序即将关闭")
        print("=" * 60)
        print("🎓 学习要点总结：")
        print("   1. 单线程GUI程序的问题：耗时任务会导致界面冻结")
        print("   2. 冻结的原因：GUI线程被阻塞，无法处理用户交互")
        print("   3. 用户体验差：冻结期间无法进行任何操作")
        print("   4. 解决思路：将耗时任务移到独立的线程中执行")
        print("   5. 下一课：学习多线程编程，解决冻结问题")
        print("=" * 60)

        super().closeEvent(event)

# ===== 程序入口 =====
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # 创建并显示窗口
    window = FreezingDemoWindow()
    window.show()

    print("🎯 使用说明：")
    print("   1. 先正常点击绿色按钮，感受流畅的界面响应")
    print("   2. 然后点击红色按钮，体验界面冻结")
    print("   3. 在冻结期间尝试操作其他按钮，观察无法响应的现象")
    print("   4. 思考：如果你在开发真实应用，用户会满意这种体验吗？")
    print()

    # 运行应用程序
    sys.exit(app.exec_())