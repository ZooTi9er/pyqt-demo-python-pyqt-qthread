#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第0课：你的第一个PyQt窗口程序
============================

这是最简单的PyQt程序，专门为完全零基础的读者设计。

学习目标：
1. 理解什么是GUI（图形用户界面）
2. 创建一个基本的窗口
3. 在窗口中放置一个按钮
4. 让按钮有点击反应

核心比喻：电灯开关
- 窗口 = 房间
- 按钮 = 电灯开关
- 点击动作 = 按下开关
- 文字变化 = 灯亮了

这个程序不讲复杂的信号槽概念，只用最直观的方式展示：
点击按钮 -> 文字变化

运行这个程序，你会看到一个带按钮的窗口。
点击按钮，看看会发生什么！
"""

import sys
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QVBoxLayout

class FirstWindow(QWidget):
    """你的第一个PyQt窗口 - 像一个简单的房间"""

    def __init__(self):
        super().__init__()

        # 第1步：设置房间的基本信息
        self.setWindowTitle("我的第一个GUI程序")
        self.setGeometry(200, 200, 350, 200)  # 位置(x,y) + 大小(宽,高)

        # 第2步：准备房间里的物品
        # 创建一个标签（像一张纸，可以显示文字）
        self.label = QLabel("你好！我是一个简单的标签", self)

        # 创建一个按钮（像电灯开关）
        self.button = QPushButton("点击我试试！", self)

        # 第3步：连接按钮的点击事件
        # 这里我们用最简单的方式：直接告诉按钮点击时调用哪个方法
        # 就像告诉开关：按下时，执行"改变文字"这个动作
        self.button.clicked.connect(self.on_button_clicked)

        # 第4步：布置房间里的物品
        # 使用垂直布局，让物品从上到下排列
        layout = QVBoxLayout()
        layout.addWidget(self.label)    # 先放标签
        layout.addWidget(self.button)   # 再放按钮
        self.setLayout(layout)          # 应用布局

    def on_button_clicked(self):
        """
        按钮被点击时调用的方法

        这个方法会在按钮被点击时自动执行。
        你可以在这里写任何想让程序做的事情。

        就像按下电灯开关后，灯会亮起来一样。
        """
        print("✅ 按钮被点击了！")  # 在控制台打印信息
        self.label.setText("太棒了！你成功点击了按钮！")  # 改变标签文字
        self.button.setText("再点一次")  # 改变按钮文字

# ===== 程序入口 =====
# 这是所有PyQt程序的标准写法，先理解即可
if __name__ == "__main__":
    # 创建应用程序对象（像开启整个餐厅）
    app = QApplication(sys.argv)

    # 创建我们的主窗口（像餐厅的主要房间）
    window = FirstWindow()

    # 显示窗口（把房间布置好，开门迎客）
    window.show()

    # 运行应用程序（开始营业，等待客人来访）
    # app.exec_()会一直运行，直到用户关闭窗口
    sys.exit(app.exec_())