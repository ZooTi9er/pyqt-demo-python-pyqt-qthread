#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第2课：自定义信号 - 创建你自己的"通讯系统"
============================================

这个程序教你如何创建自己的信号，让程序的不同部分能够相互通讯。

学习目标：
1. 理解为什么要创建自定义信号
2. 学会定义和使用自定义信号
3. 掌握业务逻辑与界面分离的概念
4. 理解对象间的解耦通讯

前置准备：
- 应该已经学习了 01_basic_signal_slot.py，理解基本的信号槽概念
- 了解什么是信号、槽和连接

核心比喻：公司内部通讯系统
- 内置信号（如按钮点击）= 标准通知（下班铃声）
- 自定义信号 = 部门间专用通讯（销售部通知生产部）
- MessageEmitter = 公司的通讯部门
- 信号 = 部门间的通知消息
- 槽 = 部门收到通知后的行动

为什么要自定义信号？
想象一个公司：
- 如果只有"下班铃声"这种标准通知，很多工作无法协调
- 销售部需要通知生产部：新订单来了！
- 财务部需要通知所有部门：发工资了！
- 人力资源部需要通知：有人要离职！

同样，在程序中：
- 按钮点击只能告诉我们"用户点了按钮"
- 但我们想知道更多：数据计算完成了、文件下载好了、网络连接成功了...
- 这些都需要自定义信号来通知！

运行这个程序，你会看到：
1. 一个消息输入框和发送按钮
2. 一个计数器按钮
3. 消息和计数的显示区域
4. 体验不同对象间如何通过自定义信号通讯
"""

import sys
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton,
                            QLabel, QLineEdit, QHBoxLayout)

class MessageEmitter(QObject):
    """
    消息发射器 - 公司的通讯部门

    这个类专门负责处理"业务逻辑"和发送通知。
    它不关心界面长什么样，只负责处理数据并发送信号。

    设计原则：
    1. 专注于业务逻辑
    2. 通过信号通知外界
    3. 不包含任何GUI组件
    4. 可以被任何GUI界面重用
    """

    # === 定义自定义信号 ===
    # 这些信号就像公司里的不同通知类型

    # message_sent: 发送了消息的通知
    # pyqtSignal(str) 表示这个信号携带一个字符串参数
    message_sent = pyqtSignal(str)

    # counter_updated: 计数器更新的通知
    # pyqtSignal(int) 表示这个信号携带一个整数参数
    counter_updated = pyqtSignal(int)

    def __init__(self, parent=None):
        """
        初始化通讯部门
        """
        super().__init__(parent)
        self._counter = 0  # 内部计数器状态

        print("📢 通讯部门已建立，准备发送通知...")

    def send_message(self, message):
        """
        发送消息方法 - 处理消息发送的业务逻辑

        这个方法模拟处理一条消息：
        1. 接收消息内容
        2. 处理消息（这里只是简单打印）
        3. 发送"消息已发送"的通知

        参数：
        message (str): 要发送的消息内容
        """
        print(f"📨 通讯部门：收到消息 '{message}'，正在处理...")

        # 业务逻辑处理（这里可以添加复杂的处理逻辑）
        # 比如：验证消息、格式化消息、保存到数据库等

        # 发送自定义信号，通知外界消息已处理
        # .emit() 方法用于发射信号
        print(f"📢 通讯部门：发送通知 'message_sent'，内容：'{message}'")
        self.message_sent.emit(message)

    def increment_counter(self):
        """
        增加计数器方法 - 模拟计数功能

        这个方法演示：
        1. 改变内部状态
        2. 发送状态变化的通知
        """
        self._counter += 1  # 更新内部计数器

        print(f"🔢 通讯部门：计数器增加到 {self._counter}")

        # 发送计数器更新的通知
        print(f"📢 通讯部门：发送通知 'counter_updated'，值：{self._counter}")
        self.counter_updated.emit(self._counter)

class MainWindow(QWidget):
    """
    主窗口 - 公司的主要办公室

    这个类负责：
    1. 显示用户界面
    2. 接收用户操作
    3. 响应通讯部门的通知
    4. 更新界面显示

    重要概念：UI与业务逻辑分离
    - 这个类只负责显示和用户交互
    - 实际的业务逻辑由 MessageEmitter 处理
    - 通过信号槽机制实现解耦通讯
    """

    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        self.setWindowTitle("第2课：自定义信号 - 公司通讯系统")
        self.setGeometry(200, 200, 450, 300)

        # === 核心设计：创建业务逻辑对象 ===
        # MessageEmitter 负责业务逻辑，MainWindow 负责界面显示
        # 这是良好的软件设计原则：分离关注点
        self.emitter = MessageEmitter()

        # 创建界面组件
        self.create_widgets()

        # 建立信号槽连接
        self.setup_connections()

        # 设置界面布局
        self.setup_layout()

        print("✅ 主窗口建立完成，通讯系统已连接！")
        print("💡 现在界面和业务逻辑已经分离，通过信号槽通讯")

    def create_widgets(self):
        """创建界面组件"""
        # 消息显示区域
        self.message_label = QLabel("📨 消息接收区: 等待消息...")
        self.message_label.setStyleSheet("QLabel { background-color: #f0f0f0; padding: 10px; border: 1px solid #ccc; }")

        # 计数器显示区域
        self.counter_label = QLabel("🔢 计数器: 0")
        self.counter_label.setStyleSheet("QLabel { background-color: #e8f5e8; padding: 10px; border: 1px solid #4caf50; }")

        # 消息输入区域
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("📝 在这里输入消息...")

        # 按钮区域
        self.send_button = QPushButton("📤 发送消息")
        self.increment_button = QPushButton("➕ 增加计数器")

    def setup_connections(self):
        """
        建立信号槽连接 - 连接办公室和通讯部门

        这里的连接展示了完整的通讯流程：
        1. 用户操作 → 调用业务逻辑方法
        2. 业务逻辑方法 → 发射自定义信号
        3. 自定义信号 → 调用UI更新方法
        """

        print("🔗 正在建立信号槽连接...")

        # === 用户操作到业务逻辑的连接 ===
        self.send_button.clicked.connect(self.on_send_clicked)
        self.increment_button.clicked.connect(self.on_increment_clicked)

        # === 自定义信号到UI更新的连接（关键！） ===
        # 这些连接让业务逻辑的变化能够自动反映到界面上
        self.emitter.message_sent.connect(self.on_message_received)
        self.emitter.counter_updated.connect(self.on_counter_updated)

        print("✅ 信号槽连接建立完成！")
        print("   • send_button.clicked → on_send_clicked")
        print("   • increment_button.clicked → on_increment_clicked")
        print("   • emitter.message_sent → on_message_received")
        print("   • emitter.counter_updated → on_counter_updated")

    def setup_layout(self):
        """设置界面布局"""
        layout = QVBoxLayout()

        # 添加标题
        title_label = QLabel("🏢 公司通讯系统演示")
        title_label.setStyleSheet("QLabel { font-size: 16px; font-weight: bold; padding: 10px; }")
        layout.addWidget(title_label)

        # 添加功能区域
        layout.addWidget(QLabel("📨 消息通讯："))
        layout.addWidget(self.message_label)
        layout.addWidget(self.input_field)
        layout.addWidget(self.send_button)

        layout.addWidget(QLabel(""))  # 分隔空行

        layout.addWidget(QLabel("🔢 计数功能："))
        layout.addWidget(self.counter_label)
        layout.addWidget(self.increment_button)

        self.setLayout(layout)

    def on_send_clicked(self):
        """
        发送按钮点击处理 - 用户操作的处理方法

        这个方法展示了：
        1. 获取用户输入
        2. 调用业务逻辑方法（不直接更新UI）
        3. 清理输入框
        """
        # 获取用户输入的消息
        message = self.input_field.text().strip()

        if not message:
            # 如果消息为空，不处理
            print("⚠️ 输入为空，不发送消息")
            return

        print(f"👤 用户操作：点击发送按钮，消息：'{message}'")

        # 关键：不直接更新UI，而是调用业务逻辑对象的方法
        # 这就是UI与业务逻辑分离的体现
        self.emitter.send_message(message)

        # 清理输入框，为下次输入做准备
        self.input_field.clear()
        self.input_field.setFocus()  # 让输入框重新获得焦点

    def on_increment_clicked(self):
        """
        计数按钮点击处理
        """
        print("👤 用户操作：点击增加计数器按钮")

        # 调用业务逻辑方法
        self.emitter.increment_counter()

    def on_message_received(self, message: str):
        """
        消息接收处理槽函数 - 响应消息发送通知

        这个方法会在 MessageEmitter 发送 message_sent 信号时被自动调用。

        参数：
        message (str): 接收到的消息内容
        """
        print(f"🖥️  界面更新：接收到消息通知，内容：'{message}'")

        # 更新界面显示
        self.message_label.setText(f"📨 消息接收区: {message}")

    def on_counter_updated(self, count: int):
        """
        计数器更新处理槽函数 - 响应计数更新通知

        这个方法会在 MessageEmitter 发送 counter_updated 信号时被自动调用。

        参数：
        count (int): 更新后的计数值
        """
        print(f"🖥️  界面更新：接收到计数更新通知，值：{count}")

        # 更新界面显示
        self.counter_label.setText(f"🔢 计数器: {count}")

# ===== 程序入口 =====
if __name__ == "__main__":
    """
    程序启动入口
    """
    print("🚀 启动自定义信号演示程序")
    print("=" * 60)
    print("📚 今天学习的内容：")
    print("   1. 为什么要自定义信号？")
    print("      - 内置信号有限，不能满足所有需求")
    print("      - 需要通知程序内部的各种事件")
    print("      - 实现业务逻辑与界面的分离")
    print("")
    print("   2. 自定义信号的核心概念：")
    print("      - pyqtSignal(参数类型) 定义信号")
    print("      - .emit(参数) 发射信号")
    print("      - .connect(槽函数) 连接信号和槽")
    print("")
    print("   3. 软件设计原则：")
    print("      - 分离关注点（UI vs 业务逻辑）")
    print("      - 解耦通讯（通过信号槽）")
    print("      - 可重用性（业务逻辑可被不同界面使用）")
    print("=" * 60)

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    print("✅ 程序启动成功！")
    print("💡 请尝试以下操作：")
    print("   • 在输入框中输入消息并点击发送")
    print("   • 多次点击'增加计数器'按钮")
    print("   • 观察控制台输出，理解信号槽的工作流程")
    print("🔄 程序正在运行中...")
    print("=" * 60)

    exit_code = app.exec_()

    print(f"\n🚪 程序结束，退出代码：{exit_code}")
    print("🎓 学习总结：")
    print("   ✅ 你已经学会了如何创建和使用自定义信号！")
    print("   ✅ 理解了业务逻辑与界面分离的重要性")
    print("   ✅ 掌握了对象间解耦通讯的方法")
    print("   📈 下一步：理解为什么需要多线程（第2.5课）")

    sys.exit(exit_code)