#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt QThread 示例程序
演示如何使用 QThread 创建响应式的 GUI 应用程序

功能：
- 进度条显示长时间运行任务的进度
- 启动按钮控制任务开始
- 工作线程处理耗时操作，避免 GUI 冻结
- 使用信号槽机制进行线程间通信
"""

import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton,
    QVBoxLayout, QProgressBar, QLabel, QHBoxLayout
)
from PyQt5.QtCore import QThread, QObject, pyqtSignal as Signal, pyqtSlot as Slot

import sys

import time

class Worker(QObject):
    progress = Signal(int)
    completed = Signal(int)

    @Slot(int)
    def do_work(self, n):
        for i in range(1, n+1):
            time.sleep(1)
            self.progress.emit(i)

        self.completed.emit(i)

class MainWindow(QMainWindow):
    #首先，在 MainWindow 类中创建一个信号：
    work_requested = Signal(int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setGeometry(100, 100, 300, 50)
        self.setWindowTitle('QThread Demo')

        # 设置控件
        self.widget = QWidget()
        layout = QVBoxLayout()
        self.widget.setLayout(layout)
        self.setCentralWidget(self.widget)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setValue(0)

        self.btn_start = QPushButton('Start', clicked=self.start)

        layout.addWidget(self.progress_bar)
        layout.addWidget(self.btn_start)
        
        
        #其次，创建 Worker 对象和工作线程：
        self.worker = Worker()
        self.worker_thread = QThread()
        
        #第三，将工作对象的进度和完成信号与主窗口的方法连接：
        self.worker.progress.connect(self.update_progress)
        self.worker.completed.connect(self.complete)
        
        # 第四，将 MainWindow 的 work_requested 信号与工作对象的 do_work 方法连接：
        self.work_requested.connect(self.worker.do_work)
        # 第五，通过调用 moveToThread() 方法将工作移动到工作线程：
        self.worker.moveToThread(self.worker_thread)

        # 最后，启动工作线程：
        self.worker_thread.start()

        # 显示窗口
        self.show()

    def start(self):
        self.btn_start.setEnabled(False)
        n = 5
        self.progress_bar.setMaximum(n)
        self.work_requested.emit(n)

    def update_progress(self, v):
        self.progress_bar.setValue(v)

    def complete(self, v):
        self.progress_bar.setValue(v)
        self.btn_start.setEnabled(True)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())