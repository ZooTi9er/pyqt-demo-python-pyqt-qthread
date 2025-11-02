#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt 单线程卡死示例程序
演示没有多线程时 GUI 会发生什么问题

功能：
- 进度条显示长时间运行任务的进度
- 启动按钮控制任务开始
- 单线程处理耗时操作，导致 GUI 完全冻结
- 用于对比分析多线程的重要性

问题：点击开始按钮后，GUI 将完全冻结 5 秒钟，无法进行任何操作
"""

import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton,
    QVBoxLayout, QProgressBar, QLabel, QHBoxLayout
)

class MainWindow(QMainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setGeometry(100, 100, 300, 50)
        self.setWindowTitle('单线程卡死示例 - GUI会冻结')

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

        # 显示窗口
        self.show()

    def start(self):
        """
        开始执行耗时任务
        注意：这是单线程版本，会导致 GUI 完全冻结！
        """
        self.btn_start.setEnabled(False)
        n = 5
        self.progress_bar.setMaximum(n)

        # 直接在主线程中执行耗时任务 - 这会导致 GUI 冻结！
        for i in range(1, n+1):
            time.sleep(1)  # 模拟耗时操作，阻塞主线程
            self.progress_bar.setValue(i)  # UI 更新被阻塞，看不到进度

        # 任务完成后恢复按钮
        self.btn_start.setEnabled(True)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())