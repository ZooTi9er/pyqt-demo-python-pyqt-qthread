from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel
from PyQt5.QtCore import QObject, QThread, pyqtSignal, Qt
import sys
import time

class Worker(QObject):
    """
    工作类，包含长时间运行的任务
    """
    # 定义信号
    finished = pyqtSignal()
    # 定义进度信号，用于报告任务进度
    progress = pyqtSignal(int)
    # 定义错误信号，用于报告任务执行中的错误
    error = pyqtSignal(str)
    
    def runLongTask(self):
        """长时间运行的任务，模拟5步操作"""
        try:
            for i in range(5):
                time.sleep(1)
                self.progress.emit(i + 1)
        except Exception as e:
            # 捕获异常并发出错误信号
            self.error.emit(f"任务执行出错: {str(e)}")
        finally:
            # 无论任务成功或失败，都发出完成信号
            self.finished.emit()

class Window(QMainWindow):
    """
    主窗口类，演示QThread防止GUI冻结
    """
    def __init__(self):
        super().__init__()
        self.clicksCount = 0  # 点击计数器
        self.setupUi()

    def setupUi(self):
        """设置用户界面"""
        self.setWindowTitle("Responsive GUI with QThread")
        self.resize(300, 150)
        self.centralWidget = QWidget()
        self.setCentralWidget(self.centralWidget)

        # Create and connect widgets
        self.clicksLabel = QLabel("Counting: 0 clicks", self)
        self.clicksLabel.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self.stepLabel = QLabel("Long-Running Step: 0", self)
        self.stepLabel.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self.countBtn = QPushButton("Click me!", self)
        self.countBtn.clicked.connect(self.countClicks)
        self.longRunningBtn = QPushButton("Long-Running Task!", self)
        self.longRunningBtn.clicked.connect(self.runLongTask)

        # Set is layout
        layout = QVBoxLayout()
        layout.addWidget(self.clicksLabel)
        layout.addWidget(self.countBtn)
        layout.addStretch()
        layout.addWidget(self.stepLabel)
        layout.addWidget(self.longRunningBtn)
        self.centralWidget.setLayout(layout)
        
    def countClicks(self):
        """计数点击次数"""
        self.clicksCount += 1
        self.clicksLabel.setText(f"Counting: {self.clicksCount} clicks")

    def reportProgress(self, n):
        """报告长时间运行任务的进度"""
        self.stepLabel.setText(f"Long-Running Step: {n}")
    
    def handleError(self, error_msg):
        """处理长时间运行任务中的错误"""
        self.stepLabel.setText(f"Error: {error_msg}")

    def runLongTask(self):
        """启动长时间运行的任务"""
        # Step 2: Create a QThread object
        # 创建线程对象
        self.thread = QThread()
        # Step 3: Create a worker object
        # 创建工作对象
        self.worker = Worker()
        # Step 4: Move worker to thread
        # 将工作对象移到线程中
        self.worker.moveToThread(self.thread)
        # Step 5: Connect signals and slots
        # 连接信号和槽
        self.thread.started.connect(self.worker.runLongTask)
        # Connect finished signal to thread quit and worker deletion
        # 连接完成信号到线程退出和工作对象删除
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        # Connect progress signal to reportProgress slot
        # 连接进度信号到报告进度槽
        self.worker.progress.connect(self.reportProgress)
        # Connect error signal to error handling slot
        # 连接错误信号到错误处理槽
        self.worker.error.connect(self.handleError)
        # Step 6: Start the thread
        self.thread.start()

        # Final resets
        # 最终重置按钮状态和进度标签
        self.longRunningBtn.setEnabled(False)
        self.thread.finished.connect(
            lambda: self.longRunningBtn.setEnabled(True)
        )
        # 重置进度标签
        self.thread.finished.connect(
            lambda: self.stepLabel.setText("Long-Running Step: 0")
        )

if __name__ == "__main__":
    # 创建应用程序实例
    app = QApplication(sys.argv)

    # 创建主窗口
    window = Window()
    window.show()

    # 启动事件循环
    sys.exit(app.exec_())