#!/usr/bin/env python3
"""
09_single_thread_signals.py
单线程信号槽演示

这个程序演示了PyQt信号槽的基本概念，
在单线程环境下的信号槽通信机制。
"""

import sys
import threading
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QLineEdit

class MessageEmitter(QObject):
    """消息发射器：演示信号槽基本概念"""
    # 定义信号（可以携带参数）
    message_sent = pyqtSignal(str)
    counter_updated = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.counter = 0
        print(f"[MessageEmitter] 创建于线程: {self.thread()}")

    def send_message(self, message: str):
        """发射消息信号"""
        print(f"[发射器] 即将发射信号: {message}")
        self.message_sent.emit(message)

    def increment_counter(self):
        """递增计数器并发射信号"""
        self.counter += 1
        print(f"[发射器] 计数器递增到: {self.counter}")
        self.counter_updated.emit(self.counter)

class MainWindow(QWidget):
    """主窗口：演示单线程信号槽"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("单线程信号槽演示")
        self.setGeometry(100, 100, 400, 300)

        print(f"[MainWindow] 创建于线程: {self.thread()}")

        # 创建GUI组件
        self.input_field = QLineEdit("输入消息", self)
        self.input_field.setPlaceholderText("在这里输入消息")

        self.label = QLabel("等待消息...", self)
        self.counter_label = QLabel("计数: 0", self)

        self.send_button = QPushButton("发送消息", self)
        self.counter_button = QPushButton("点击计数", self)

        # 创建信号发射器
        self.emitter = MessageEmitter()

        # 建立信号槽连接
        self.setup_connections()

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.input_field)
        layout.addWidget(self.send_button)
        layout.addWidget(self.counter_button)
        layout.addWidget(self.label)
        layout.addWidget(self.counter_label)
        self.setLayout(layout)

        print("应用程序启动，请在GUI中进行操作...")

    def setup_connections(self):
        """建立所有信号槽连接"""
        print("\n=== 建立信号槽连接 ===")

        # 按钮点击信号连接到槽函数
        self.send_button.clicked.connect(self.on_send_clicked)
        print("✓ send_button.clicked -> on_send_clicked")

        self.counter_button.clicked.connect(self.on_counter_clicked)
        print("✓ counter_button.clicked -> on_counter_clicked")

        # 发射器的信号连接到主窗口的槽函数
        self.emitter.message_sent.connect(self.on_message_received)
        print("✓ emitter.message_sent -> on_message_received")

        self.emitter.counter_updated.connect(self.on_counter_updated)
        print("✓ emitter.counter_updated -> on_counter_updated")

        print("=== 所有信号槽连接完成 ===\n")

    def on_send_clicked(self):
        """发送按钮点击槽函数"""
        message = self.input_field.text()
        print(f"[主窗口] 发送按钮被点击，消息: {message}")
        print(f"[主窗口] 当前线程: {self.thread()}")
        self.emitter.send_message(message)

    def on_counter_clicked(self):
        """计数按钮点击槽函数"""
        print(f"[主窗口] 计数按钮被点击")
        print(f"[主窗口] 当前线程: {self.thread()}")
        self.emitter.increment_counter()

    def on_message_received(self, message: str):
        """接收消息的槽函数"""
        print(f"[主窗口] 接收到信号，消息: {message}")
        print(f"[主窗口] 槽函数执行线程: {self.thread()}")
        self.label.setText(f"接收到消息: {message}")

    def on_counter_updated(self, count: int):
        """接收计数更新的槽函数"""
        print(f"[主窗口] 计数更新为: {count}")
        print(f"[主窗口] 槽函数执行线程: {self.thread()}")
        self.counter_label.setText(f"计数: {count}")

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("\n[主窗口] 窗口即将关闭")
        super().closeEvent(event)

def main():
    """主函数"""
    print("=== 单线程信号槽演示程序 ===")
    print("这个程序演示了PyQt信号槽的基本概念")
    print("所有操作都在主线程中同步执行\n")

    app = QApplication(sys.argv)

    print(f"[主函数] QApplication创建于线程: {app.thread()}")
    print(f"[主函数] 主线程ID: {id(threading.current_thread())}")

    window = MainWindow()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 在文本框中输入消息")
    print("2. 点击'发送消息'按钮观察信号传递")
    print("3. 点击'点击计数'按钮观察计数器更新")
    print("4. 观察控制台输出了解执行流程")
    print("5. 关闭窗口退出程序\n")

    print("=== 程序已启动，等待用户操作 ===\n")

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