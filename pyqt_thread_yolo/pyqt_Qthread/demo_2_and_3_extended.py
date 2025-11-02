import sys
import time
import requests
from abc import ABC, abstractmethod
from typing import Optional
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QProgressBar, QLabel, QMessageBox
)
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

class DownloadWorker(BaseWorker):
    """网络下载任务工作者 (I/O密集型)"""

    def __init__(self, url: str) -> None:
        super().__init__()
        # 参数验证
        if not url or not isinstance(url, str):
            raise ValueError("URL必须是非空字符串")
        self._url = url

    @pyqtSlot()
    def run_task(self) -> None:
        """执行下载任务"""
        try:
            print(f"[DownloadWorker] 开始下载: {self._url}")
            with requests.get(self._url, stream=True, timeout=10) as r:
                r.raise_for_status()
                total_size = int(r.headers.get('content-length', 0))
                downloaded_size = 0

                for chunk in r.iter_content(chunk_size=8192):
                    if not self._is_running:
                        self._emit_error("下载被用户中止")
                        return

                    downloaded_size += len(chunk)
                    if total_size > 0:
                        percent = int((downloaded_size / total_size) * 100)
                        self._emit_progress(percent, 100)
                        print(f"[DownloadWorker] 下载进度: {percent}%")

            if self._is_running:
                self._emit_progress(100, 100)
                print("[DownloadWorker] 下载完成！")
                self._emit_finished()

        except Exception as e:
            print(f"[DownloadWorker] 下载出错: {str(e)}")
            self._emit_error(f"下载失败: {str(e)}")

class CalculationWorker(BaseWorker):
    """科学计算任务工作者 (CPU密集型)"""

    def __init__(self, max_number: int) -> None:
        super().__init__()
        # 参数验证
        if not isinstance(max_number, int) or max_number <= 0:
            raise ValueError("最大数字必须是正整数")
        self._max_number = max_number

    @pyqtSlot()
    def run_task(self) -> None:
        """执行素数计算任务"""
        try:
            print(f"[CalculationWorker] 开始计算素数，范围: 1 - {self._max_number}")
            count = 0
            for num in range(2, self._max_number + 1):
                if not self._is_running:
                    self._emit_error("计算被用户中止")
                    return

                if self.is_prime(num):
                    count += 1

                # 每计算1000个数更新一次进度
                if num % 1000 == 0:
                    percent = int((num / self._max_number) * 100)
                    self._emit_progress(percent, 100)
                    print(f"[CalculationWorker] 计算进度: {percent}%, 已找到素数: {count}个")

            if self._is_running:
                self._emit_progress(100, 100)
                print(f"[CalculationWorker] 计算完成！共找到 {count} 个素数")
                self._emit_finished()

        except Exception as e:
            print(f"[CalculationWorker] 计算出错: {str(e)}")
            self._emit_error(f"计算失败: {str(e)}")

    def is_prime(self, n):
        """判断是否为素数"""
        if n <= 1:
            return False
        if n <= 3:
            return True
        if n % 2 == 0 or n % 3 == 0:
            return False
        i = 5
        w = 2
        while i * i <= n:
            if n % i == 0:
                return False
            i += w
            w = 6 - w
        return True

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("示例 2 & 3: QThread 扩展 - 多任务类型 (使用BaseWorker)")
        self.setGeometry(100, 100, 500, 250)

        # 创建UI组件
        self.downloadButton = QPushButton("开始下载 (I/O密集型)")
        self.calculateButton = QPushButton("开始计算 (CPU密集型)")
        self.stopButton = QPushButton("停止当前任务")
        self.progressBar = QProgressBar()
        self.statusLabel = QLabel("请选择一个任务开始")

        # 设置布局
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.downloadButton)
        button_layout.addWidget(self.calculateButton)

        main_layout = QVBoxLayout()
        main_layout.addLayout(button_layout)
        main_layout.addWidget(self.stopButton)
        main_layout.addWidget(self.progressBar)
        main_layout.addWidget(self.statusLabel)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # 连接信号
        self.downloadButton.clicked.connect(self.start_download_task)
        self.calculateButton.clicked.connect(self.start_calculation_task)
        self.stopButton.clicked.connect(self.stop_task)
        self.stopButton.setEnabled(False)

        # 初始化线程和工作者
        self.thread: Optional[QThread] = None
        self.worker: Optional[BaseWorker] = None

    def start_generic_task(self, worker_class, *args) -> None:
        """通用任务启动方法"""
        # 重复启动保护
        if self.thread is not None and self.thread.isRunning():
            QMessageBox.warning(self, '任务冲突', '已有任务正在运行中！\n请先停止当前任务再开始新任务。')
            return

        try:
            # 创建线程和工作者
            self.thread = QThread()
            self.worker = worker_class(*args)
            self.worker.moveToThread(self.thread)

            # 连接信号槽
            self.thread.started.connect(self.worker.run_task)
            self.worker.finished.connect(self.task_finished)
            self.worker.progress.connect(self.update_progress)
            self.worker.error.connect(self.task_error)
            self.worker.finished.connect(self.thread.quit)
            self.worker.finished.connect(self.worker.deleteLater)
            self.thread.finished.connect(self.thread.deleteLater)
            self.thread.finished.connect(self.clear_thread_references)

            # 启动线程
            self.thread.start()
            self.set_ui_for_task(True)

        except Exception as e:
            QMessageBox.critical(self, '启动错误', f'任务启动失败: {str(e)}')
            self.reset_ui_state()

    def start_download_task(self) -> None:
        """启动下载任务"""
        url = "https://speed.hetzner.de/100MB.bin"  # 测试文件下载URL
        self.statusLabel.setText("准备开始下载...")
        self.start_generic_task(DownloadWorker, url)

    def start_calculation_task(self) -> None:
        """启动计算任务"""
        max_num = 100000  # 计算1-100000的素数
        self.statusLabel.setText("准备开始计算...")
        self.start_generic_task(CalculationWorker, max_num)

    def stop_task(self) -> None:
        """停止当前任务"""
        if self.worker:
            self.worker.stop()
            self.statusLabel.setText("正在停止任务...")

    def reset_ui_state(self) -> None:
        """重置UI状态"""
        self.downloadButton.setEnabled(True)
        self.calculateButton.setEnabled(True)
        self.stopButton.setEnabled(False)
        self.statusLabel.setText("请选择一个任务开始")
        self.progressBar.setValue(0)

    @pyqtSlot(int)
    def update_progress(self, value: int) -> None:
        """更新进度条"""
        self.progressBar.setValue(value)

    @pyqtSlot()
    def task_finished(self) -> None:
        """任务完成处理"""
        self.statusLabel.setText("任务成功完成！")
        self.set_ui_for_task(False)

    @pyqtSlot(str)
    def task_error(self, message: str) -> None:
        """任务错误处理"""
        self.statusLabel.setText(f"任务失败: {message}")
        self.set_ui_for_task(False)
        if self.thread and self.thread.isRunning():
            self.thread.quit()

    def set_ui_for_task(self, is_running: bool) -> None:
        """设置UI状态"""
        self.downloadButton.setEnabled(not is_running)
        self.calculateButton.setEnabled(not is_running)
        self.stopButton.setEnabled(is_running)

        if not is_running:
            self.progressBar.setValue(0)

    @pyqtSlot()
    def clear_thread_references(self) -> None:
        """清理线程引用"""
        self.thread = None
        self.worker = None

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
                print("正在清理资源...")
                self.stop_task()
                if self.thread and self.thread.isRunning():
                    self.thread.quit()
                    if not self.thread.wait(3000):  # 3秒超时
                        print("警告：正常退出超时，强制终止线程")
                        self.thread.terminate()
                        self.thread.wait(1000)  # 等待1秒确保终止
            else:
                event.ignore()
                return

        super().closeEvent(event)
        print("程序已退出")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    print("程序启动成功！")
    print("操作说明：")
    print("1. 点击'开始下载'测试I/O密集型任务（网络下载）")
    print("2. 点击'开始计算'测试CPU密集型任务（素数计算）")
    print("3. 观察进度条实时更新，UI界面保持响应")
    print("4. 可以拖动窗口或进行其他操作")
    print("5. 点击'停止'按钮可以中止当前任务")
    print("6. 查看控制台输出了解任务执行详情")
    print("7. 关闭窗口时会自动清理资源")
    print("8. 现在使用统一的BaseWorker基类架构")

    sys.exit(app.exec_())