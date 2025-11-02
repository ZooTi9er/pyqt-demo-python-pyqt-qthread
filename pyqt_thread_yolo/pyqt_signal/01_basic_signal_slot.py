#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第1课：信号与槽基础 - 程序如何"响应"用户操作
===============================================

这是真正的第一个信号槽程序，建立在最简单窗口程序的基础上。

学习目标：
1. 理解什么是"信号"（用户的操作通知）
2. 理解什么是"槽"（程序的响应动作）
3. 学会连接信号和槽（建立操作和响应的关系）
4. 体验PyQt的响应式编程特点

前置准备：
- 应该已经学习了 00_hello_gui.py，了解最基本的PyQt程序结构
- 知道如何创建窗口和基本组件

核心比喻：门铃系统
- 信号（Signal）= 门铃响（有人按了门铃）
- 槽（Slot）= 主人开门（听到铃声后的动作）
- 连接（Connect）= 电线连接门铃和主人的耳朵
- 用户点击按钮 = 客人按门铃
- 程序响应 = 主人开门

这个程序的核心思想：
"当用户点击按钮时，程序应该做出响应"

运行这个程序，你会看到：
1. 一个显示"请点击下面的按钮"的标签
2. 一个写着"点击我!"的按钮
3. 点击按钮后，标签的文字会改变

这就是最简单的"响应式"程序！
"""

import sys
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QVBoxLayout

class BasicSignalSlotApp(QWidget):
    """
    基础信号槽应用程序 - 演示门铃系统

    这个类继承自QWidget，是我们的主窗口。
    它包含了一个按钮和一个标签，展示最简单的信号槽连接。
    """

    def __init__(self):
        """
        初始化方法 - 设置我们的"房子"

        在这里我们要：
        1. 设置房子的基本信息（标题、大小）
        2. 准备房子里的物品（按钮、标签）
        3. 安装门铃系统（连接信号和槽）
        4. 布置房间（设置布局）
        """

        # 调用父类的初始化方法（这是标准做法）
        super().__init__()

        # === 第1步：设置房子的基本信息 ===
        self.setWindowTitle("第1课：信号与槽基础 - 门铃系统演示")
        self.setGeometry(200, 200, 350, 180)  # 位置(x,y) + 大小(宽,高)

        # === 第2步：准备房子里的物品 ===
        # 创建一个标签（像一块信息牌，可以显示文字）
        self.label = QLabel("👋 请点击下面的按钮", self)

        # 创建一个按钮（像门铃按钮）
        self.button = QPushButton("🔔 按我试试（门铃）", self)

        # === 第3步：安装门铃系统（关键步骤！） ===
        # 这是信号槽的核心：建立连接关系
        # 语法：信号源.信号.connect(槽函数)

        # 解释这行代码：
        # self.button      - 门铃按钮（信号源）
        # .clicked         - 门铃响（信号：按钮被点击）
        # .connect         - 安装电线（建立连接）
        # self.on_button_clicked - 主人开门（槽函数：响应动作）

        print("🔧 正在安装门铃系统...")
        print("   门铃按钮：", self.button.text())
        print("   连接到：on_button_clicked 方法")
        print("   连接状态：✅ 已连接")

        self.button.clicked.connect(self.on_button_clicked)

        # === 第4步：布置房间（设置布局） ===
        # 使用垂直布局，让物品从上到下排列
        layout = QVBoxLayout()
        layout.addWidget(self.label)    # 先放信息牌
        layout.addWidget(self.button)   # 再放门铃按钮
        self.setLayout(layout)          # 应用布局

        print("✅ 房间布置完成！程序启动成功。")
        print("💡 现在可以点击按钮，测试门铃系统是否工作正常。")

    def on_button_clicked(self):
        """
        槽函数 - 主人听到门铃声后的动作

        这个方法会在按钮被点击时自动执行。
        它是一个"槽"（Slot），专门用来响应"按钮被点击"这个"信号"（Signal）。

        就像主人听到门铃声后，会去开门一样，
        这个方法会在按钮被点击时，改变标签的文字。
        """

        print("\n🔔 叮咚！门铃响了！")
        print("📍 槽函数 on_button_clicked 被调用")
        print("📍 正在执行响应动作...")

        # 改变标签的文字 - 这是我们的"开门"动作
        self.label.setText("🎉 太棒了！门铃系统工作正常！")

        # 同时改变按钮的文字，提供反馈
        self.button.setText("✅ 门铃已响应")

        print("✅ 响应完成！标签文字已更新。")
        print("💡 现在你理解了：")
        print("   1. 用户点击按钮 = 按门铃")
        print("   2. 按钮发出clicked信号 = 门铃响")
        print("   3. 程序调用槽函数 = 主人听到铃声")
        print("   4. 槽函数改变界面 = 主人开门")

# ===== 程序入口 =====
# 这是所有PyQt程序的标准模板，先理解即可，后面会详细解释

if __name__ == "__main__":
    """
    程序入口点 - 开启我们的"餐厅"

    这里的代码负责：
    1. 创建应用程序对象
    2. 创建主窗口
    3. 显示窗口
    4. 运行程序的事件循环
    """

    print("🚀 启动 PyQt 信号槽演示程序")
    print("=" * 50)
    print("📚 今天学习的内容：")
    print("   1. 信号（Signal）- 用户的操作通知")
    print("   2. 槽（Slot）- 程序的响应动作")
    print("   3. 连接（Connect）- 建立操作和响应的关系")
    print("=" * 50)

    # 创建应用程序对象（像开启整个餐厅的电力系统）
    # QApplication 管理整个GUI程序的生命周期
    app = QApplication(sys.argv)

    # 创建我们的主窗口（像餐厅的主要房间）
    window = BasicSignalSlotApp()

    # 显示窗口（把房间布置好，开门迎客）
    # 调用show()方法后，窗口才会显示在屏幕上
    window.show()

    print("🎯 窗口已显示！请点击按钮测试信号槽机制。")
    print("💡 提示：点击按钮后观察控制台输出和界面变化。")
    print("🔄 程序正在运行中，等待用户操作...")
    print("=" * 50)

    # 运行应用程序（开始营业，等待客人来访）
    # app.exec_()会启动程序的事件循环，程序会一直运行直到用户关闭窗口
    # 在事件循环中，程序会等待并处理各种事件（鼠标点击、键盘输入等）
    exit_code = app.exec_()

    print(f"🚪 程序结束，退出代码：{exit_code}")
    print("🎓 学习总结：")
    print("   ✅ 你已经学会了最基本的信号槽连接！")
    print("   ✅ 理解了信号（用户的操作）和槽（程序的响应）")
    print("   ✅ 体验了PyQt的响应式编程特点")
    print("   📈 下一步：学习更复杂的信号槽应用")

    # 退出程序
    sys.exit(exit_code)