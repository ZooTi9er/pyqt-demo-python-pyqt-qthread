#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_01_Basic_Concept.py - QThread基础概念演示

本实验演示PyQt多线程的核心概念：
1. QThread作为线程管理器（而非工作执行者）
2. Worker作为业务逻辑执行者（继承QObject）
3. MainWindow作为UI控制器（协调线程和Worker）
4. moveToThread机制的工作原理
5. 信号槽的跨线程通信

对应文档：pyqt_qthread_class.md 第一部分：核心类的职责解析
"""

import sys
import time
import threading
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt
from PyQt5.QtGui import QFont

class ConceptWorker(QObject):
    """
    概念演示Worker - 纯业务逻辑执行者
    展示Worker的设计原则和职责
    """

    # 信号定义 - 与主线程通信的接口
    progress = pyqtSignal(int)           # 进度信号
    finished = pyqtSignal()              # 完成信号
    debug_info = pyqtSignal(str)         # 调试信息信号

    def __init__(self, task_name="概念演示任务"):
        super().__init__()
        self.task_name = task_name
        self._is_running = True
        self.main_thread_id = threading.current_thread().ident

    @pyqtSlot()
    def execute(self):
        """
        执行方法 - 必须用@pyqtSlot装饰
        这个方法将在工作线程中执行
        """
        # 发送线程信息调试
        current_thread_id = threading.current_thread().ident
        self.debug_info.emit(f"任务开始: {self.task_name}")
        self.debug_info.emit(f"主线程ID: {self.main_thread_id}")
        self.debug_info.emit(f"当前线程ID: {current_thread_id}")
        self.debug_info.emit(f"是否在不同线程: {current_thread_id != self.main_thread_id}")

        # 执行模拟的业务逻辑
        total_steps = 10
        for step in range(1, total_steps + 1):
            if not self._is_running:
                self.debug_info.emit("任务被中断")
                break

            # 模拟耗时操作
            time.sleep(0.5)

            # 发射进度信号（线程安全的跨线程通信）
            progress_percent = int((step / total_steps) * 100)
            self.progress.emit(progress_percent)
            self.debug_info.emit(f"完成步骤 {step}/{total_steps} ({progress_percent}%)")

        if self._is_running:
            self.debug_info.emit("任务完成！")
            self.finished.emit()

    def stop(self):
        """优雅停止任务"""
        self._is_running = False

class ConceptWindow(QMainWindow):
    """
    概念演示主窗口 - UI控制器
    展示如何管理和协调QThread与Worker
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_01: QThread基础概念演示")
        self.setGeometry(100, 100, 800, 600)

        # 线程和Worker的引用
        self.thread = None
        self.worker = None

        # 初始化UI
        self._setup_ui()

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("PyQt QThread 三方协作模型演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 概念说明
        concept_group = QGroupBox("核心概念说明")
        concept_layout = QVBoxLayout()

        concept_text = QLabel(
            "• QThread: 线程管理器（存在于主线程，管理独立线程）\n"
            "• Worker: 业务逻辑执行者（继承QObject，移动到工作线程）\n"
            "• MainWindow: UI控制器（协调线程和Worker）\n"
            "• moveToThread: 改变Worker的线程亲和性\n"
            "• 信号槽: 跨线程安全通信机制"
        )
        concept_text.setFont(QFont("Courier", 10))
        concept_layout.addWidget(concept_text)
        concept_group.setLayout(concept_layout)
        main_layout.addWidget(concept_group)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.start_button = QPushButton("开始演示")
        self.stop_button = QPushButton("停止演示")
        self.clear_button = QPushButton("清空日志")

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.clear_button)
        main_layout.addLayout(button_layout)

        # 进度显示
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("任务进度:"))
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        self.status_label = QLabel("准备就绪")
        progress_layout.addWidget(self.status_label)
        main_layout.addLayout(progress_layout)

        # 调试信息显示
        debug_group = QGroupBox("调试信息 - 线程执行追踪")
        debug_layout = QVBoxLayout()
        self.debug_text = QTextEdit()
        self.debug_text.setFont(QFont("Courier", 9))
        self.debug_text.setMaximumHeight(300)
        debug_layout.addWidget(self.debug_text)
        debug_group.setLayout(debug_layout)
        main_layout.addWidget(debug_group)

        central_widget.setLayout(main_layout)

        # 连接信号
        self.start_button.clicked.connect(self.start_demo)
        self.stop_button.clicked.connect(self.stop_demo)
        self.clear_button.clicked.connect(self.clear_debug)

        # 初始状态
        self.stop_button.setEnabled(False)

    def start_demo(self):
        """启动演示 - 展示完整的三方协作流程"""
        # 防止重复启动
        if self.thread and self.thread.isRunning():
            self.status_label.setText("演示正在运行中...")
            return

        # 清空调试信息
        self.debug_text.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("正在初始化...")

        self._add_debug_log("=" * 50)
        self._add_debug_log("开始演示PyQt QThread三方协作模型")
        self._add_debug_log("=" * 50)

        # 步骤1：创建线程管理器（QThread）
        self._add_debug_log("步骤1: 创建QThread对象（线程管理器）")
        self.thread = QThread()
        self._add_debug_log(f"  QThread对象创建完成，对象ID: {id(self.thread)}")

        # 步骤2：创建业务执行者（Worker）
        self._add_debug_log("步骤2: 创建Worker对象（业务执行者）")
        self.worker = ConceptWorker("基础概念演示")
        self._add_debug_log(f"  Worker对象创建完成，对象ID: {id(self.worker)}")

        # 步骤3：将Worker移动到线程（关键步骤）
        self._add_debug_log("步骤3: 将Worker移动到QThread（改变线程亲和性）")
        self.worker.moveToThread(self.thread)
        self._add_debug_log("  ✓ Worker已移动到新线程的执行环境")

        # 步骤4：建立信号槽连接（通信桥梁）
        self._add_debug_log("步骤4: 建立信号槽连接（通信桥梁）")
        self._connect_signals()

        # 步骤5：启动线程
        self._add_debug_log("步骤5: 启动QThread")
        self.thread.start()
        self._add_debug_log("  ✓ QThread已启动，Worker将在新线程中执行")

        # 更新UI状态
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("演示运行中...")

    def _connect_signals(self):
        """建立信号槽连接的标准模式"""
        # 线程生命周期连接
        self.thread.started.connect(self.worker.execute)          # 线程启动时执行任务
        self.worker.finished.connect(self.thread.quit)           # 任务完成时退出线程
        self.worker.finished.connect(self.worker.deleteLater)    # 清理Worker对象
        self.thread.finished.connect(self.thread.deleteLater)    # 清理线程对象

        # 调试和状态连接
        self.worker.debug_info.connect(self.add_debug_log)       # 调试信息
        self.worker.progress.connect(self.update_progress)        # 进度更新
        self.worker.finished.connect(self.demo_finished)         # 演示完成

        self._add_debug_log("  ✓ 信号槽连接建立完成")
        self._add_debug_log("    - thread.started → worker.execute")
        self._add_debug_log("    - worker.finished → thread.quit")
        self._add_debug_log("    - worker.progress → update_progress")
        self._add_debug_log("    - worker.debug_info → add_debug_log")

    def stop_demo(self):
        """停止演示"""
        if self.worker:
            self.worker.stop()
            self.status_label.setText("正在停止演示...")
            self._add_debug_log("用户请求停止演示...")

    def update_progress(self, value):
        """更新进度 - 在主线程中执行"""
        self.progress_bar.setValue(value)
        self.status_label.setText(f"演示进行中... {value}%")

    def demo_finished(self):
        """演示完成处理 - 在主线程中执行"""
        self.status_label.setText("演示完成！")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

        self._add_debug_log("=" * 50)
        self._add_debug_log("演示完成！资源已自动清理")
        self._add_debug_log("=" * 50)

        # 清理引用
        self._cleanup()

    def add_debug_log(self, message):
        """添加调试日志"""
        timestamp = time.strftime("%H:%M:%S")
        self.debug_text.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.debug_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _add_debug_log(self, message):
        """内部调试日志方法"""
        self.add_debug_log(message)

    def clear_debug(self):
        """清空调试信息"""
        self.debug_text.clear()
        self.progress_bar.setValue(0)
        self.status_label.setText("准备就绪")

    def _cleanup(self):
        """清理资源引用"""
        self.thread = None
        self.worker = None

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        if self.thread and self.thread.isRunning():
            # 优雅停止
            self.worker.stop()
            self.thread.quit()

            # 等待线程结束，但设置超时
            if not self.thread.wait(3000):
                # 超时后强制终止
                self.thread.terminate()
                self.thread.wait(1000)

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = ConceptWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()