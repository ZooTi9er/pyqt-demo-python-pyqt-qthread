#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第1.5课：理解事件 - 程序如何"感知"用户操作
=========================================

这个程序帮助你理解什么是"事件"，以及PyQt是如何处理事件的。

学习目标：
1. 理解"事件"的概念
2. 看到不同类型的事件
3. 了解事件是如何被处理的
4. 为学习信号槽做铺垫

核心比喻：门铃系统
- 用户操作 = 客人按门铃
- 事件 = 门铃声
- 事件处理 = 主人听到铃声去开门
- 事件循环 = 主人一直在家里等待门铃响

在这个程序中，我们会：
1. 监听多种事件（鼠标点击、移动、键盘输入等）
2. 显示每种事件的详细信息
3. 理解PyQt是如何"知道"用户做了什么

运行这个程序，尝试：
- 点击窗口的不同位置
- 移动鼠标
- 按键盘上的键
- 调整窗口大小

看看控制台会输出什么信息！
"""

import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QMouseEvent, QKeyEvent

class EventDemoWindow(QWidget):
    """事件演示窗口 - 像一个装有监控设备的房间"""

    def __init__(self):
        super().__init__()

        # 设置窗口基本信息
        self.setWindowTitle("事件理解演示 - 点击、移动、按键试试看！")
        self.setGeometry(300, 300, 500, 400)

        # 创建显示信息的标签
        self.info_label = QLabel("请尝试各种操作，观察控制台输出", self)
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setWordWrap(True)

        # 创建状态标签
        self.status_label = QLabel("等待事件发生...", self)
        self.status_label.setAlignment(Qt.AlignCenter)

        # 设置布局
        layout = QVBoxLayout()
        layout.addWidget(self.info_label)
        layout.addWidget(self.status_label)
        self.setLayout(layout)

        # 设置窗口可以接收键盘事件
        self.setFocusPolicy(Qt.StrongFocus)

        print("🎯 事件演示程序启动！")
        print("📍 请尝试以下操作：")
        print("   • 在窗口中点击鼠标")
        print("   • 移动鼠标")
        print("   • 按键盘上的任意键")
        print("   • 调整窗口大小")
        print("=" * 50)

    def mousePressEvent(self, event: QMouseEvent):
        """
        鼠标按下事件 - 客人按门铃

        当用户点击鼠标时，PyQt会自动调用这个方法。
        event对象包含了点击的详细信息（位置、按钮等）。
        """
        button_name = "左键" if event.button() == Qt.LeftButton else "右键"
        position = f"({event.x()}, {event.y()})"

        print(f"🖱️  鼠标事件：{button_name}被点击在位置 {position}")

        # 更新状态显示
        self.status_label.setText(f"鼠标{button_name}点击在 {position}")

        # 调用父类方法，确保事件正常处理
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        """
        鼠标移动事件 - 客人在门前走动

        当鼠标在窗口中移动时被调用。
        注意：只有启用了鼠标跟踪才会持续触发。
        """
        # 这里我们只在特定情况下显示，避免信息过多
        if event.buttons() == Qt.NoButton:  # 没有按键时
            print(f"   鼠标移动到：({event.x()}, {event.y()})")

        super().mouseMoveEvent(event)

    def keyPressEvent(self, event: QKeyEvent):
        """
        键盘按下事件 - 客人敲门

        当用户按下键盘上的键时被调用。
        """
        key_name = event.text()
        if key_name:  # 如果是可显示字符
            print(f"⌨️  键盘事件：按键 '{key_name}' 被按下")
            self.status_label.setText(f"按键 '{key_name}' 被按下")
        else:  # 特殊键（如方向键、回车等）
            print(f"⌨️  键盘事件：特殊键被按下 (代码: {event.key()})")
            self.status_label.setText("特殊键被按下")

        super().keyPressEvent(event)

    def resizeEvent(self, event):
        """
        窗口大小改变事件 - 客人调整房间大小

        当用户调整窗口大小时被调用。
        """
        old_size = event.oldSize()
        new_size = event.size()

        print(f"📐 窗口大小改变：{old_size.width()}x{old_size.height()} → {new_size.width()}x{new_size.height()}")
        self.status_label.setText(f"窗口大小：{new_size.width()}x{new_size.height()}")

        super().resizeEvent(event)

    def closeEvent(self, event):
        """
        窗口关闭事件 - 客人离开

        当用户尝试关闭窗口时被调用。
        """
        print("🚪 窗口即将关闭，程序结束")
        print("=" * 50)
        print("💡 事件总结：")
        print("   • 事件就是用户的各种操作")
        print("   • PyQt通过重写特定方法来处理事件")
        print("   • 事件对象包含了操作的详细信息")
        print("   • 下一课我们将学习更优雅的处理方式：信号槽")

        super().closeEvent(event)

# ===== 程序入口 =====
if __name__ == "__main__":
    # 创建应用程序
    app = QApplication(sys.argv)

    # 创建并显示事件演示窗口
    window = EventDemoWindow()
    window.show()

    # 启用鼠标跟踪，这样mouseMoveEvent会持续触发
    window.setMouseTracking(True)

    print("💡 知识点：")
    print("   1. 事件 = 用户的操作（点击、按键、移动等）")
    print("   2. 事件处理 = 程序对用户操作的响应")
    print("   3. 事件循环 = 程序持续等待并处理事件")
    print("   4. 事件对象 = 包含事件详细信息的载体")
    print()

    # 运行应用程序
    sys.exit(app.exec_())