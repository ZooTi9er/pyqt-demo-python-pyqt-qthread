import sys
import time
from abc import ABC, abstractmethod
from typing import Optional
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton, QProgressBar, QLabel, QMessageBox
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot

class BaseWorker(QObject, ABC):
    """抽象基类，定义所有Worker的标准接口和通用行为"""

    # 标准化信号定义
    progress = pyqtSignal(int)      # 进度更新信号 (0-100)
    finished = pyqtSignal()        # 任务完成信号
    error = pyqtSignal(str)        # 错误信号

    def __init__(self) -> None:
        super().__init__()
        self._is_running = True     # 运行状态标志

    @abstractmethod
    @pyqtSlot()
    def run_task(self) -> None:
        """执行具体任务的抽象方法，子类必须实现"""
        pass

    @pyqtSlot()
    def stop(self) -> None:
        """停止任务执行"""
        self._is_running = False

    def _emit_progress(self, value: int, max_value: int = 100) -> None:
        """安全的进度发射方法"""
        percent = min(int((value / max_value) * 100), 100)
        self.progress.emit(percent)

    def _emit_error(self, message: str) -> None:
        """安全的错误发射方法"""
        print(f"[{self.__class__.__name__}] 错误: {message}")
        self.error.emit(message)

    def _emit_finished(self) -> None:
        """安全的完成发射方法"""
        print(f"[{self.__class__.__name__}] 任务完成")
        self.finished.emit()

# 步骤 1: 定义"计数专家"
class Worker(BaseWorker):
    """简单计数任务工作者 - 用于演示基础功能"""

    def __init__(self) -> None:
        super().__init__()

    @pyqtSlot()
    def run_task(self) -> None:
        """一个耗时的计数任务"""
        try:
            for i in range(1, 101):
                if not self._is_running:
                    self._emit_error("任务被用户中止")
                    return
                time.sleep(0.05)  # 模拟耗时操作
                self._emit_progress(i, 100)
            self._emit_finished()
        except Exception as e:
            self._emit_error(f"计数任务出错: {str(e)}")

# 步骤 2: 创建"CEO" - 主窗口
class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("示例 1: QThread 基础 - 使用BaseWorker")
        self.setGeometry(100, 100, 400, 200)

        # 创建UI组件
        self.startButton = QPushButton("开始计数")
        self.stopButton = QPushButton("停止")
        self.progressBar = QProgressBar()
        self.statusLabel = QLabel("请开始任务")

        # 设置布局
        layout = QVBoxLayout()
        layout.addWidget(self.startButton)
        layout.addWidget(self.stopButton)
        layout.addWidget(self.progressBar)
        layout.addWidget(self.statusLabel)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # 连接信号
        self.startButton.clicked.connect(self.start_task)
        self.stopButton.clicked.connect(self.stop_task)
        self.stopButton.setEnabled(False)

        # 初始化线程和工作者
        self.thread: Optional[QThread] = None
        self.worker: Optional[Worker] = None

    def start_task(self) -> None:
        """启动任务"""
        # 重复启动保护
        if self.thread is not None and self.thread.isRunning():
            QMessageBox.warning(self, '任务冲突', '已有任务正在运行中！')
            return

        try:
            # 创建线程和工作者
            self.thread = QThread()
            self.worker = Worker()
            self.worker.moveToThread(self.thread)

            # 连接信号槽
            self.thread.started.connect(self.worker.run_task)
            self.worker.finished.connect(self.thread.quit)
            self.worker.finished.connect(self.worker.deleteLater)
            self.thread.finished.connect(self.thread.deleteLater)
            self.worker.progress.connect(self.update_progress)
            self.worker.finished.connect(self.task_finished)
            self.worker.error.connect(self.task_error)

            # 启动线程
            self.thread.start()

            # 更新UI状态
            self.startButton.setEnabled(False)
            self.stopButton.setEnabled(True)
            self.statusLabel.setText("正在计数...")
            self.progressBar.setValue(0)

        except Exception as e:
            QMessageBox.critical(self, '启动错误', f'任务启动失败: {str(e)}')
            self.reset_ui_state()

    def reset_ui_state(self) -> None:
        """重置UI状态"""
        self.startButton.setEnabled(True)
        self.stopButton.setEnabled(False)
        self.statusLabel.setText("请开始任务")
        self.progressBar.setValue(0)

    def stop_task(self) -> None:
        """停止任务"""
        if self.worker:
            self.worker.stop()
            self.statusLabel.setText("正在停止任务...")

    @pyqtSlot(int)
    def update_progress(self, value: int) -> None:
        """更新进度条"""
        self.progressBar.setValue(value)
        self.statusLabel.setText(f"正在计数... {value}%")

    @pyqtSlot()
    def task_finished(self) -> None:
        """任务完成处理"""
        self.statusLabel.setText("任务完成或已中止！")
        self.startButton.setEnabled(True)
        self.stopButton.setEnabled(False)
        self.progressBar.setValue(100 if self.progressBar.value() > 0 else 0)

    @pyqtSlot(str)
    def task_error(self, message: str) -> None:
        """任务错误处理"""
        self.statusLabel.setText(f"任务失败: {message}")
        self.startButton.setEnabled(True)
        self.stopButton.setEnabled(False)

    def closeEvent(self, event) -> None:
        """安全的应用关闭处理"""
        if self.thread and self.thread.isRunning():
            reply = QMessageBox.question(
                self, '确认退出',
                '任务正在运行中，是否强制退出？\n强制退出可能导致数据丢失。',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.stop_task()
                if self.thread and self.thread.isRunning():
                    self.thread.quit()
                    if not self.thread.wait(2000):  # 2秒超时
                        print("警告：正常退出超时，强制终止线程")
                        self.thread.terminate()
                        self.thread.wait(1000)  # 等待1秒确保终止
            else:
                event.ignore()
                return

        super().closeEvent(event)
        print("程序已安全退出")

# 步骤 3: 运行程序
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    print("程序启动成功！")
    print("操作说明：")
    print("1. 点击'开始计数'按钮开始后台计数任务")
    print("2. 观察进度条实时更新，UI界面保持响应")
    print("3. 可以拖动窗口或进行其他操作")
    print("4. 点击'停止'按钮可以中止任务")
    print("5. 关闭窗口时会自动清理资源")
    print("6. 现在使用统一的BaseWorker基类架构")

    sys.exit(app.exec_())