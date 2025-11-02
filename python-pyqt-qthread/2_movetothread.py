"""
使用 PyQt 的 QThread 防止 GUI 冻结的演示程序

这个程序演示了如何使用 QThread 将长时间运行的任务移到工作线程中，
从而防止 GUI 应用程序在执行耗时操作时变得无响应。

功能特性：
- 点击计数功能，展示GUI在长时间任务运行时仍然响应
- 长时间运行任务，使用工作线程执行，避免GUI冻结
- 进度报告，通过信号槽机制安全地更新GUI
- 完整的线程生命周期管理，包括资源清理

基于 pyqt_qthread_tutorial.md 教程实现
"""

import sys
import time
from PyQt5.QtCore import QObject, QThread, pyqtSignal, Qt
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout
)

# Step 1: Create a worker class
class Worker(QObject):
    """
    工作类，包含长时间运行的任务
    """
    # 定义信号
    finished = pyqtSignal()
    # 定义进度信号，用于报告任务进度
    progress = pyqtSignal(int)
    # 定义错误信号，用于错误处理
    error = pyqtSignal(str)

    def runLongTask(self):
        """长时间运行的任务，模拟5步操作"""
        try:
            for i in range(5):
                time.sleep(1)
                self.progress.emit(i + 1)
            self.finished.emit()
        except Exception as e:
            # 错误处理
            self.error.emit(str(e))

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
        # 连接计数按钮的点击信号到槽函数
        self.longRunningBtn = QPushButton("Long-Running Task!", self)
        # 连接长时间任务按钮的点击信号到槽函数
        self.longRunningBtn.clicked.connect(self.runLongTask)

        # Set the layout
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
        """处理Worker发出的错误信号"""
        print(f"任务执行出错: {error_msg}")
        # 可以在这里显示错误对话框
        # QMessageBox.warning(self, "错误", f"任务执行失败：{error_msg}")
        # 重置按钮状态和进度标签
        self.longRunningBtn.setEnabled(True)
        self.stepLabel.setText("Long-Running Step: 0")

    def cleanup(self):
        """手动清理资源"""
        if hasattr(self, 'thread') and self.thread and self.thread.isRunning():
            self.thread.quit()
            self.thread.wait(3000)  # 等待3秒

    def runLongTask(self):
        """启动长时间运行的任务"""
        # 创建新线程前先清理旧的
        if hasattr(self, 'thread') and self.thread and self.thread.isRunning():
            self.thread.quit()
            self.thread.wait(3000)  # 等待线程结束
            
        # Step 2: Create a QThread object
        # 创建线程对象
        self.thread = QThread()
        # Step 3: Create a worker object
        # 创建工作对象
        self.worker = Worker()
        # Step 4: Move worker to the thread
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
        # Connect error signal to handleError slot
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