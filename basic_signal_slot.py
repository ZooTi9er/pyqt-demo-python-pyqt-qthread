import sys
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QPushButton, QLineEdit

class SignalEmitter(QObject):
    """信号发射器：负责产生信号"""
    # 定义一个信号，携带字符串参数
    message_sent = pyqtSignal(str)

    def __init__(self):
        super().__init__()

    def send_message(self, message):
        """发射信号的方法"""
        print(f"[发射器] 即将发射信号: {message}")
        self.message_sent.emit(message)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("基础信号槽示例（单线程）")
        self.setGeometry(100, 100, 400, 250)

        # 创建UI组件
        self.input_field = QLineEdit("输入消息", self)
        self.input_field.setPlaceholderText("在这里输入消息")

        self.label = QLabel("等待消息...", self)
        self.send_button = QPushButton("发送消息", self)
        self.counter_button = QPushButton("点击计数", self)

        # 创建信号发射器
        self.emitter = SignalEmitter()

        # 连接信号槽
        self.send_button.clicked.connect(self.on_send_clicked)
        self.counter_button.clicked.connect(self.on_counter_clicked)
        # 关键：将发射器的信号连接到窗口的槽函数
        self.emitter.message_sent.connect(self.on_message_received)

        # 计数器
        self.click_count = 0

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.input_field)
        layout.addWidget(self.send_button)
        layout.addWidget(self.counter_button)
        layout.addWidget(self.label)
        self.setLayout(layout)

    def on_send_clicked(self):
        """按钮点击的槽函数"""
        message = self.input_field.text()
        print(f"[主窗口] 发送按钮被点击，消息: {message}")
        # 调用发射器的方法，这将触发信号
        self.emitter.send_message(message)

    def on_counter_clicked(self):
        """计数按钮的槽函数"""
        self.click_count += 1
        counter_message = f"按钮被点击了 {self.click_count} 次"
        print(f"[主窗口] {counter_message}")
        self.label.setText(counter_message)

    def on_message_received(self, message):
        """接收信号的槽函数"""
        print(f"[主窗口] 接收到信号，消息: {message}")
        self.label.setText(f"接收到消息: {message}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    print("应用程序启动，请在GUI中进行操作...")
    sys.exit(app.exec_())