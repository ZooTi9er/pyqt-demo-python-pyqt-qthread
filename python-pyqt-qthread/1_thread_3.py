import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout,
    QPushButton, QProgressBar, QLabel
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QObject

# ====================================
# Worker 类（用于线程一）
# ====================================
class Worker1(QThread):
    progress = pyqtSignal(int)
    
    def __init__(self, interval_ms=50, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = False
    
    def run(self):
        self._running = True
        value = 0
        while self._running:
            value = (value + 1) % 101
            self.progress.emit(value)
            self.msleep(self._interval_ms)
    
    def stop(self):
        self._running = False
        self.wait()


# ====================================
# Worker 类（用于线程二）
# ====================================
class Worker2(QThread):
    progress = pyqtSignal(int)
    
    def __init__(self, interval_ms=80, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = False
    
    def run(self):
        self._running = True
        value = 0
        while self._running:
            value = (value + 1) % 101
            self.progress.emit(value)
            self.msleep(self._interval_ms)
    
    def stop(self):
        self._running = False
        self.wait()


# ====================================
# Worker 类（用于线程三）
# ====================================
class Worker3(QThread):
    progress = pyqtSignal(int)
    
    def __init__(self, interval_ms=40, parent=None):
        super().__init__(parent)
        self._interval_ms = interval_ms
        self._running = False
    
    def run(self):
        self._running = True
        value = 0
        while self._running:
            value = (value + 1) % 101
            self.progress.emit(value)
            self.msleep(self._interval_ms)
    
    def stop(self):
        self._running = False
        self.wait()


# ====================================
# 主窗口类
# ====================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MainWindow — 多线程示例")
        self.setGeometry(300, 150, 500, 300)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        title = QLabel("Testing threads (each separate implementation)")
        main_layout.addWidget(title)

        # --- 线程1 UI ---
        row1 = QHBoxLayout()
        self.start1_btn = QPushButton("Start Thread 1")
        self.stop1_btn = QPushButton("Stop Thread 1")
        self.bar1 = QProgressBar()
        self.bar1.setFormat("%p%")
        row1.addWidget(self.start1_btn)
        row1.addWidget(self.stop1_btn)
        row1.addWidget(self.bar1)
        main_layout.addLayout(row1)

        # --- 线程2 UI ---
        row2 = QHBoxLayout()
        self.start2_btn = QPushButton("Start Thread 2")
        self.stop2_btn = QPushButton("Stop Thread 2")
        self.bar2 = QProgressBar()
        self.bar2.setFormat("%p%")
        row2.addWidget(self.start2_btn)
        row2.addWidget(self.stop2_btn)
        row2.addWidget(self.bar2)
        main_layout.addLayout(row2)

        # --- 线程3 UI ---
        row3 = QHBoxLayout()
        self.start3_btn = QPushButton("Start Thread 3")
        self.stop3_btn = QPushButton("Stop Thread 3")
        self.bar3 = QProgressBar()
        self.bar3.setFormat("%p%")
        row3.addWidget(self.start3_btn)
        row3.addWidget(self.stop3_btn)
        row3.addWidget(self.bar3)
        main_layout.addLayout(row3)

        # 绑定按钮事件
        self.start1_btn.clicked.connect(self.handle_start1)
        self.stop1_btn.clicked.connect(self.handle_stop1)
        self.start2_btn.clicked.connect(self.handle_start2)
        self.stop2_btn.clicked.connect(self.handle_stop2)
        self.start3_btn.clicked.connect(self.handle_start3)
        self.stop3_btn.clicked.connect(self.handle_stop3)

        # 初始化 worker 对象为 None
        self.worker1 = None
        self.worker2 = None
        self.worker3 = None

    # --- 线程1 控制 ---
    def handle_start1(self):
        if self.worker1 is None or not self.worker1.isRunning():
            self.worker1 = Worker1(interval_ms=50)
            self.worker1.progress.connect(self.bar1.setValue)
            self.worker1.start()
        else:
            print("Thread1 已在运行")

    def handle_stop1(self):
        if self.worker1 is not None and self.worker1.isRunning():
            self.worker1.stop()
            print("Thread1 已停止")

    # --- 线程2 控制 ---
    def handle_start2(self):
        if self.worker2 is None or not self.worker2.isRunning():
            self.worker2 = Worker2(interval_ms=80)
            self.worker2.progress.connect(self.bar2.setValue)
            self.worker2.start()
        else:
            print("Thread2 已在运行")

    def handle_stop2(self):
        if self.worker2 is not None and self.worker2.isRunning():
            self.worker2.stop()
            print("Thread2 已停止")

    # --- 线程3 控制 ---
    def handle_start3(self):
        if self.worker3 is None or not self.worker3.isRunning():
            self.worker3 = Worker3(interval_ms=40)
            self.worker3.progress.connect(self.bar3.setValue)
            self.worker3.start()
        else:
            print("Thread3 已在运行")

    def handle_stop3(self):
        if self.worker3 is not None and self.worker3.isRunning():
            self.worker3.stop()
            print("Thread3 已停止")


# ====================================
# 程序入口
# ====================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
