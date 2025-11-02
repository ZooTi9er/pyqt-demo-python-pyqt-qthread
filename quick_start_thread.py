import sys
import time
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QPushButton

class WorkerThread(QThread):
    update_message = pyqtSignal(str)

    def run(self):
        self.update_message.emit("工作线程开始...")
        time.sleep(2)
        self.update_message.emit("工作线程进行中...")
        time.sleep(2)
        self.update_message.emit("工作线程完成！")

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("快速开始：信号槽基本示例")
        self.setGeometry(100, 100, 400, 200)

        self.label = QLabel("初始消息", self)
        self.start_button = QPushButton("启动工作线程", self)
        self.start_button.clicked.connect(self.start_worker)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.start_button)
        self.setLayout(layout)

        self.worker = WorkerThread()
        self.worker.update_message.connect(self.update_label)
        self.worker.finished.connect(self.worker_finished)

    def start_worker(self):
        self.label.setText("正在启动工作线程...")
        self.start_button.setEnabled(False)
        self.worker.start()

    def update_label(self, message):
        self.label.setText(message)

    def worker_finished(self):
        self.start_button.setEnabled(True)
        print("工作线程已结束。")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())