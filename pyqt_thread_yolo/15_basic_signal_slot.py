#!/usr/bin/env python3
"""
15_basic_signal_slot.py
基础信号槽通信（单线程）

这个程序演示了PyQt信号槽的基础概念，
在单线程环境下的信号槽通信机制。
"""

import sys
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QTextEdit

class Counter(QObject):
    """计数器对象：演示信号槽基础概念"""
    # 定义信号
    count_changed = pyqtSignal(int)     # 计数变化信号
    limit_reached = pyqtSignal(int)     # 达到限制信号

    def __init__(self, max_count=10):
        super().__init__()
        self.max_count = max_count
        self.current_count = 0
        print(f"[Counter] 创建计数器，最大值: {max_count}")

    def increment(self):
        """递增计数"""
        if self.current_count < self.max_count:
            self.current_count += 1
            print(f"[Counter] 计数递增到: {self.current_count}")
            self.count_changed.emit(self.current_count)

            # 检查是否达到限制
            if self.current_count >= self.max_count:
                print(f"[Counter] 达到最大限制: {self.current_count}")
                self.limit_reached.emit(self.current_count)
        else:
            print(f"[Counter] 已达到最大限制，无法递增")

    def reset(self):
        """重置计数器"""
        self.current_count = 0
        print(f"[Counter] 计数器已重置")
        self.count_changed.emit(self.current_count)

    def get_count(self):
        """获取当前计数"""
        return self.current_count

class SignalEmitter(QObject):
    """信号发射器：演示复杂的信号连接"""
    # 定义多种类型的信号
    text_signal = pyqtSignal(str)
    number_signal = pyqtSignal(int)
    combined_signal = pyqtSignal(str, int)
    list_signal = pyqtSignal(list)

    def __init__(self):
        super().__init__()
        print(f"[SignalEmitter] 创建信号发射器")

    def emit_text(self, text):
        """发射文本信号"""
        print(f"[SignalEmitter] 发射文本信号: {text}")
        self.text_signal.emit(text)

    def emit_number(self, number):
        """发射数字信号"""
        print(f"[SignalEmitter] 发射数字信号: {number}")
        self.number_signal.emit(number)

    def emit_combined(self, text, number):
        """发射组合信号"""
        print(f"[SignalEmitter] 发射组合信号: {text}, {number}")
        self.combined_signal.emit(text, number)

    def emit_list(self, data):
        """发射列表信号"""
        print(f"[SignalEmitter] 发射列表信号: {data}")
        self.list_signal.emit(data)

class MainWindow(QWidget):
    """主窗口：接收和响应各种信号"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("基础信号槽通信演示")
        self.setGeometry(100, 100, 500, 400)

        # 创建对象
        self.counter = Counter(max_count=10)
        self.emitter = SignalEmitter()

        # 创建GUI组件
        self.create_widgets()

        # 设置布局
        self.setup_layout()

        # 建立信号槽连接
        self.setup_connections()

        print("[MainWindow] 主窗口创建完成")

    def create_widgets(self):
        """创建GUI组件"""
        # 计数器部分
        self.count_label = QLabel("计数: 0")
        self.increment_button = QPushButton("递增计数")
        self.reset_button = QPushButton("重置计数")

        # 信号发射器部分
        self.text_button = QPushButton("发射文本信号")
        self.number_button = QPushButton("发射数字信号")
        self.combined_button = QPushButton("发射组合信号")
        self.list_button = QPushButton("发射列表信号")

        # 显示区域
        self.display_text = QTextEdit()
        self.display_text.setReadOnly(True)
        self.display_text.setMaximumHeight(150)

    def setup_layout(self):
        """设置布局"""
        layout = QVBoxLayout()

        # 计数器区域
        layout.addWidget(QLabel("=== 计数器演示 ==="))
        layout.addWidget(self.count_label)
        button_layout1 = QVBoxLayout()
        button_layout1.addWidget(self.increment_button)
        button_layout1.addWidget(self.reset_button)
        layout.addLayout(button_layout1)

        # 信号发射器区域
        layout.addWidget(QLabel("=== 信号发射器演示 ==="))
        button_layout2 = QVBoxLayout()
        button_layout2.addWidget(self.text_button)
        button_layout2.addWidget(self.number_button)
        button_layout2.addWidget(self.combined_button)
        button_layout2.addWidget(self.list_button)
        layout.addLayout(button_layout2)

        # 显示区域
        layout.addWidget(QLabel("=== 信号接收日志 ==="))
        layout.addWidget(self.display_text)

        self.setLayout(layout)

    def setup_connections(self):
        """建立所有信号槽连接"""
        print("\n=== 建立信号槽连接 ===")

        # 计数器信号连接
        self.counter.count_changed.connect(self.on_count_changed)
        print("✓ counter.count_changed -> on_count_changed")

        self.counter.limit_reached.connect(self.on_limit_reached)
        print("✓ counter.limit_reached -> on_limit_reached")

        # 按钮信号连接
        self.increment_button.clicked.connect(self.on_increment_clicked)
        print("✓ increment_button.clicked -> on_increment_clicked")

        self.reset_button.clicked.connect(self.on_reset_clicked)
        print("✓ reset_button.clicked -> on_reset_clicked")

        # 信号发射器信号连接
        self.emitter.text_signal.connect(self.on_text_received)
        print("✓ emitter.text_signal -> on_text_received")

        self.emitter.number_signal.connect(self.on_number_received)
        print("✓ emitter.number_signal -> on_number_received")

        self.emitter.combined_signal.connect(self.on_combined_received)
        print("✓ emitter.combined_signal -> on_combined_received")

        self.emitter.list_signal.connect(self.on_list_received)
        print("✓ emitter.list_signal -> on_list_received")

        # 按钮信号连接
        self.text_button.clicked.connect(self.on_emit_text_clicked)
        self.number_button.clicked.connect(self.on_emit_number_clicked)
        self.combined_button.clicked.connect(self.on_emit_combined_clicked)
        self.list_button.clicked.connect(self.on_emit_list_clicked)

        print("=== 所有信号槽连接完成 ===\n")

    # 按钮槽函数
    def on_increment_clicked(self):
        """递增按钮点击"""
        self.counter.increment()

    def on_reset_clicked(self):
        """重置按钮点击"""
        self.counter.reset()

    def on_emit_text_clicked(self):
        """发射文本信号按钮点击"""
        texts = ["Hello", "World", "PyQt", "信号槽", "编程"]
        import random
        text = random.choice(texts)
        self.emitter.emit_text(text)

    def on_emit_number_clicked(self):
        """发射数字信号按钮点击"""
        import random
        number = random.randint(1, 100)
        self.emitter.emit_number(number)

    def on_emit_combined_clicked(self):
        """发射组合信号按钮点击"""
        import random
        texts = ["计数", "数值", "索引", "编号"]
        text = random.choice(texts)
        number = random.randint(1, 100)
        self.emitter.emit_combined(text, number)

    def on_emit_list_clicked(self):
        """发射列表信号按钮点击"""
        import random
        data = [random.randint(1, 100) for _ in range(5)]
        self.emitter.emit_list(data)

    # 计数器信号槽函数
    def on_count_changed(self, count):
        """计数变化槽函数"""
        print(f"[MainWindow] 接收到计数变化信号: {count}")
        self.count_label.setText(f"计数: {count}")
        self.append_log(f"计数更新: {count}")

    def on_limit_reached(self, count):
        """达到限制槽函数"""
        print(f"[MainWindow] 接收到限制达到信号: {count}")
        self.append_log(f"⚠️ 达到最大限制: {count}")

    # 信号发射器槽函数
    def on_text_received(self, text):
        """文本信号槽函数"""
        print(f"[MainWindow] 接收到文本信号: {text}")
        self.append_log(f"文本信号: {text}")

    def on_number_received(self, number):
        """数字信号槽函数"""
        print(f"[MainWindow] 接收到数字信号: {number}")
        self.append_log(f"数字信号: {number}")

    def on_combined_received(self, text, number):
        """组合信号槽函数"""
        print(f"[MainWindow] 接收到组合信号: {text}, {number}")
        self.append_log(f"组合信号: {text} = {number}")

    def on_list_received(self, data):
        """列表信号槽函数"""
        print(f"[MainWindow] 接收到列表信号: {data}")
        data_str = ", ".join(map(str, data))
        self.append_log(f"列表信号: [{data_str}]")

    def append_log(self, message):
        """添加日志信息"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        self.display_text.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.display_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("\n[MainWindow] 窗口即将关闭")
        super().closeEvent(event)

def main():
    """主函数"""
    print("=== 基础信号槽通信演示 ===")
    print("这个程序演示了PyQt信号槽的基础概念")
    print("在单线程环境下的信号槽通信机制\n")

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 使用计数器部分了解基础信号槽")
    print("2. 使用信号发射器部分了解不同类型的信号")
    print("3. 观察日志区域了解信号传递过程")
    print("4. 注意信号槽的执行顺序")
    print("5. 关闭窗口退出程序\n")

    print("=== 程序已启动 ===\n")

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