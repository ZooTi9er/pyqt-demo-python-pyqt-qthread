#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UHDMSYS 多线程框架模板
"""

import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton,
    QVBoxLayout, QProgressBar, QLabel
)
from PyQt5.QtCore import QObject, QThread, pyqtSignal as Signal, pyqtSlot as Slot

# ——— 通用 Worker 基类 ———
class BaseWorker(QObject):
    started = Signal(str)
    finished = Signal(str)
    error = Signal(str, str)
    # 可扩展信号
    # progress: (task_name, value) 例如用于载入、保存
    progress = Signal(str, int)

    def __init__(self, name="worker"):
        super().__init__()
        self.name = name
        self._running = False

    @Slot()
    def start(self):
        """启动工作流程（子类重写）"""
        self._running = True
        self.started.emit(self.name)
        try:
            self.run()
        except Exception as e:
            self.error.emit(self.name, str(e))
        self.finished.emit(self.name)
        self._running = False

    def run(self):
        """子类必须实现"""
        raise NotImplementedError

    def stop(self):
        """请求停止"""
        self._running = False

# ——— 各个专用 Worker 示例 ———
class HardwareWorker(BaseWorker):
    @Slot()
    def run(self):
        # 模拟硬件初始化、相机/激光开关
        for i in range(5):
            if not self._running:
                break
            time.sleep(0.5)
            self.progress.emit(self.name, int((i+1)/5*100))
        # 硬件准备完毕
        # ..实际代码替换处..
        # 若失败则 raise Exception
        return

class VideoStreamWorker(BaseWorker):
    frame_ready = Signal(object)  # 可以发出 QImage 或 numpy 数组

    @Slot()
    def run(self):
        # 模拟视频流处理
        count = 0
        while self._running and count < 10:
            time.sleep(0.3)
            frame = f"frame_{count}"
            self.frame_ready.emit(frame)
            self.progress.emit(self.name, count+1)
            count += 1
        # 关闭流
        return

class NeuralWorker(BaseWorker):
    result_ready = Signal(object)

    @Slot(object)
    def process_frame(self, frame):
        # 模拟 AI 检测
        if not self._running:
            return
        time.sleep(0.2)
        result = f"detected_on_{frame}"
        self.result_ready.emit((frame, result))

    @Slot()
    def run(self):
        # 如果设计成轮询模式
        while self._running:
            time.sleep(1)
        return

class IOWorker(BaseWorker):
    @Slot(object, object)
    def save(self, frame, result):
        # 模拟保存
        time.sleep(0.2)
        self.progress.emit(self.name, 100)
        # ..写数据库/文件..
        return

# ——— 主窗口 ———
class MainWindow(QMainWindow):
    request_start = Signal()
    request_stop = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("UHDMSYS Demo Framework")
        self.setGeometry(100, 100, 400, 200)

        # UI 控件
        self.btn_start = QPushButton("Start", clicked=self.on_start)
        self.btn_stop = QPushButton("Stop", clicked=self.on_stop)
        self.label_status = QLabel("Status: Idle")
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)

        layout = QVBoxLayout()
        layout.addWidget(self.btn_start)
        layout.addWidget(self.btn_stop)
        layout.addWidget(self.label_status)
        layout.addWidget(self.progress_bar)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # 创建线程 & worker
        self._threads = {}
        self._workers = {}

        # 硬件线程
        hw_worker = HardwareWorker("hardware")
        hw_thread = QThread()
        hw_worker.moveToThread(hw_thread)
        hw_thread.started.connect(hw_worker.start)
        hw_worker.progress.connect(self.on_progress)
        hw_worker.finished.connect(lambda name: self.on_worker_finished(name))
        hw_worker.error.connect(lambda name, err: self.on_worker_error(name, err))
        self._workers["hardware"] = hw_worker
        self._threads["hardware"] = hw_thread

        # 视频线程
        vs_worker = VideoStreamWorker("video")
        vs_thread = QThread()
        vs_worker.moveToThread(vs_thread)
        vs_thread.started.connect(vs_worker.start)
        vs_worker.progress.connect(self.on_progress)
        vs_worker.frame_ready.connect(self.on_frame_ready)
        vs_worker.finished.connect(lambda name: self.on_worker_finished(name))
        vs_worker.error.connect(lambda name, err: self.on_worker_error(name, err))
        self._workers["video"] = vs_worker
        self._threads["video"] = vs_thread

        # 神经网络线程
        nn_worker = NeuralWorker("neural")
        nn_thread = QThread()
        nn_worker.moveToThread(nn_thread)
        nn_thread.started.connect(nn_worker.start)
        # Link frame -> neural
        # When video emits frame_ready, send to neural.process_frame
        vs_worker.frame_ready.connect(nn_worker.process_frame)
        nn_worker.result_ready.connect(self.on_result_ready)
        nn_worker.progress.connect(self.on_progress)
        nn_worker.finished.connect(lambda name: self.on_worker_finished(name))
        nn_worker.error.connect(lambda name, err: self.on_worker_error(name, err))
        self._workers["neural"] = nn_worker
        self._threads["neural"] = nn_thread

        # IO 线程
        io_worker = IOWorker("io")
        io_thread = QThread()
        io_worker.moveToThread(io_thread)
        io_thread.started.connect(io_worker.start)
        io_worker.progress.connect(self.on_progress)
        io_worker.finished.connect(lambda name: self.on_worker_finished(name))
        io_worker.error.connect(lambda name, err: self.on_worker_error(name, err))
        self._workers["io"] = io_worker
        self._threads["io"] = io_thread

    def on_start(self):
        self.label_status.setText("Status: Starting …")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

        # 启动线程顺序
        for name, thread in self._threads.items():
            thread.start()

        # 启动各 worker 的 run 会自动触发（线程 started 信号连接了 worker.start）
        self._workers["hardware"]._running = True
        self._workers["video"]._running = True
        self._workers["neural"]._running = True
        self._workers["io"]._running = True

    def on_stop(self):
        self.label_status.setText("Status: Stopping …")
        # 请求停止
        for name, worker in self._workers.items():
            worker.stop()
        # 退出线程
        for name, thread in self._threads.items():
            thread.quit()
            thread.wait()
        self.label_status.setText("Status: Idle")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress_bar.setValue(0)

    @Slot(str,int)
    def on_progress(self, worker_name, value):
        self.label_status.setText(f"Worker {worker_name}: progress {value}%")
        self.progress_bar.setValue(value)

    @Slot(object)
    def on_frame_ready(self, frame):
        # 在 UI 线程中处理接收到的视频帧
        # 例如展示缩略图、触发检测等
        self.label_status.setText(f"Frame received: {frame}")

    @Slot(object)
    def on_result_ready(self, result):
        frame, det = result
        self.label_status.setText(f"Result: {det} from {frame}")
        # 可触发保存
        self._workers["io"].save(frame, det)

    def on_worker_finished(self, name):
        self.label_status.setText(f"Worker {name} finished")

    def on_worker_error(self, name, err):
        self.label_status.setText(f"Worker {name} error: {err}")
        # 可考虑停止所有线程或提示用户

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
