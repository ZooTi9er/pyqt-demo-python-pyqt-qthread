#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_05_Common_Mistakes.py - 常见错误做法对比演示

本实验演示PyQt多线程中常见的错误做法和正确解决方案：
1. 错误1：在工作线程中直接操作UI
2. 错误2：忘记处理资源清理
3. 错误3：阻塞主线程的wait操作
4. 错误4：继承QThread执行业务逻辑
5. 错误5：跨线程共享未保护的数据

对应文档：pyqt_qthread_class.md 第五部分：常见问题与最佳实践 (line 905-994)
"""

import sys
import time
import traceback
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTabWidget, QCheckBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt
from PyQt5.QtGui import QFont

# ============================================================================
# 错误做法示例
# ============================================================================

class BadWorker_UI(QObject):
    """
    错误做法1：在工作线程中直接操作UI
    这会导致程序崩溃！
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self, label, progress_bar):
        super().__init__()
        self.label = label  # 保存UI控件引用 - 危险！
        self.progress_bar = progress_bar  # 保存UI控件引用 - 危险！
        self._is_running = True

    @pyqtSlot()
    def run_task(self):
        """
        危险！在工作线程中操作UI
        这会导致程序崩溃或不可预期的行为
        """
        try:
            for i in range(1, 101):
                if not self._is_running:
                    break

                # 危险！在工作线程中直接操作UI控件
                self.label.setText(f"正在处理... {i}%")  # ❌ 会导致崩溃！
                self.progress_bar.setValue(i)           # ❌ 这也是危险的！

                time.sleep(0.01)

            self.finished.emit()
        except Exception as e:
            print(f"BadWorker错误: {str(e)}")
            traceback.print_exc()

    def stop(self):
        self._is_running = False

class BadWorker_NoCleanup(QObject):
    """
    错误做法2：忘记处理资源清理
    这会导致内存泄漏！
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._is_running = True

    @pyqtSlot()
    def run_task(self):
        """执行任务，但没有清理机制"""
        for i in range(1, 101):
            if not self._is_running:
                break

            self.progress.emit(i)
            time.sleep(0.01)

        self.finished.emit()

    def stop(self):
        self._is_running = False

class BadThread_Inheritance(QThread):
    """
    错误做法3：继承QThread执行业务逻辑
    这是过时且不推荐的做法
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self, task_params):
        super().__init__()
        self.task_params = task_params
        self._is_running = True

    def run(self):
        """
        ❌ 错误做法：在QThread的run方法中包含业务逻辑
        这违反了单一职责原则
        """
        try:
            total_steps = self.task_params.get('steps', 100)

            for i in range(1, total_steps + 1):
                if not self._is_running:
                    break

                time.sleep(0.01)
                progress = int((i / total_steps) * 100)
                self.progress.emit(progress)

            if self._is_running:
                self.finished.emit()

        except Exception as e:
            print(f"BadThread错误: {str(e)}")

    def stop(self):
        self._is_running = False

# ============================================================================
# 正确做法示例
# ============================================================================

class GoodWorker_Signal(QObject):
    """
    正确做法：通过信号槽安全通信
    """
    update_text = pyqtSignal(str)      # 定义信号
    update_progress = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._is_running = True

    @pyqtSlot()
    def run_task(self):
        """
        ✅ 正确做法：通过信号通知主线程更新UI
        """
        for i in range(1, 101):
            if not self._is_running:
                break

            # 安全！通过信号发射数据到主线程
            self.update_text.emit(f"正在处理... {i}%")
            self.update_progress.emit(i)

            time.sleep(0.01)

        self.finished.emit()

    def stop(self):
        self._is_running = False

class GoodWorker_Cleanup(QObject):
    """
    正确做法：建立完整的清理连接链
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    status_message = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._is_running = True

    @pyqtSlot()
    def run_task(self):
        """执行任务"""
        for i in range(1, 101):
            if not self._is_running:
                break

            self.progress.emit(i)
            time.sleep(0.01)

        if self._is_running:
            self.status_message.emit("任务完成，将自动清理资源")
            self.finished.emit()

    def stop(self):
        self._is_running = False

class GoodWorker_MoveToThread(QObject):
    """
    正确做法：使用moveToThread模式
    """
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    status_message = pyqtSignal(str)

    def __init__(self, task_params):
        super().__init__()
        self.task_params = task_params
        self._is_running = True

    @pyqtSlot()
    def execute(self):
        """
        ✅ 正确做法：纯业务逻辑，不涉及线程管理
        """
        try:
            total_steps = self.task_params.get('steps', 100)

            for i in range(1, total_steps + 1):
                if not self._is_running:
                    break

                time.sleep(0.01)
                progress = int((i / total_steps) * 100)
                self.progress.emit(progress)

            if self._is_running:
                self.status_message.emit("任务完成")
                self.finished.emit()

        except Exception as e:
            self.status_message.emit(f"任务失败: {str(e)}")

    def stop(self):
        self._is_running = False

class ComparisonWindow(QMainWindow):
    """
    错误做法对比演示窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_05: 常见错误做法对比演示")
        self.setGeometry(100, 100, 1200, 800)

        # 线程引用
        self.bad_thread = None
        self.bad_worker_cleanup = None
        self.bad_thread_cleanup = None
        self.good_worker_signal = None
        self.good_worker_cleanup = None
        self.good_worker_movetothread = None
        self.good_thread = None

        # 初始化UI
        self._setup_ui()

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("PyQt多线程常见错误做法对比演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：UI操作错误
        self._create_ui_operation_tab(tab_widget)

        # 选项卡2：资源清理错误
        self._create_resource_cleanup_tab(tab_widget)

        # 选项卡3：继承vs组合
        self._create_inheritance_vs_composition_tab(tab_widget)

        # 选项卡4：阻塞操作错误
        self._create_blocking_operation_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        self.status_label = QLabel("准备就绪")
        main_layout.addWidget(self.status_label)

        central_widget.setLayout(main_layout)

    def _create_ui_operation_tab(self, parent):
        """创建UI操作错误选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("错误说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 错误做法：在工作线程中直接操作UI控件\n"
            "   • 这会导致程序崩溃或不可预期的行为\n"
            "   • UI控件只能在主线程中操作\n\n"
            "✅ 正确做法：通过信号槽进行跨线程通信\n"
            "   • 在工作线程中发射信号\n"
            "   • 在主线程中通过槽函数接收信号并更新UI"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 对比演示区域
        demo_layout = QHBoxLayout()

        # 错误做法演示
        bad_group = QGroupBox("❌ 错误做法（会显示警告）")
        bad_layout = QVBoxLayout()
        self.bad_label = QLabel("等待开始...")
        self.bad_progress = QProgressBar()
        self.bad_button = QPushButton("开始错误演示")
        bad_layout.addWidget(self.bad_label)
        bad_layout.addWidget(self.bad_progress)
        bad_layout.addWidget(self.bad_button)
        bad_group.setLayout(bad_layout)
        demo_layout.addWidget(bad_group)

        # 正确做法演示
        good_group = QGroupBox("✅ 正确做法")
        good_layout = QVBoxLayout()
        self.good_label = QLabel("等待开始...")
        self.good_progress = QProgressBar()
        self.good_button = QPushButton("开始正确演示")
        good_layout.addWidget(self.good_label)
        good_layout.addWidget(self.good_progress)
        good_layout.addWidget(self.good_button)
        good_group.setLayout(good_layout)
        demo_layout.addWidget(good_group)

        layout.addLayout(demo_layout)

        # 日志区域
        log_group = QGroupBox("执行日志")
        log_layout = QVBoxLayout()
        self.ui_log = QTextEdit()
        self.ui_log.setFont(QFont("Courier", 9))
        self.ui_log.setMaximumHeight(150)
        log_layout.addWidget(self.ui_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "UI操作错误")

        # 连接信号
        self.bad_button.clicked.connect(self._demo_bad_ui_operation)
        self.good_button.clicked.connect(self._demo_good_ui_operation)

    def _create_resource_cleanup_tab(self, parent):
        """创建资源清理错误选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("错误说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 错误做法：忘记处理资源清理\n"
            "   • 会导致内存泄漏\n"
            "   • 线程对象永远不会被删除\n\n"
            "✅ 正确做法：建立完整的清理连接链\n"
            "   • worker.finished → thread.quit\n"
            "   • worker.finished → worker.deleteLater\n"
            "   • thread.finished → thread.deleteLater"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 对比演示
        demo_layout = QHBoxLayout()

        # 错误做法
        bad_group = QGroupBox("❌ 错误做法（内存泄漏）")
        bad_layout = QVBoxLayout()
        self.bad_cleanup_progress = QProgressBar()
        self.bad_cleanup_button = QPushButton("开始无清理演示")
        bad_layout.addWidget(self.bad_cleanup_progress)
        bad_layout.addWidget(self.bad_cleanup_button)
        bad_group.setLayout(bad_layout)
        demo_layout.addWidget(bad_group)

        # 正确做法
        good_group = QGroupBox("✅ 正确做法（自动清理）")
        good_layout = QVBoxLayout()
        self.good_cleanup_progress = QProgressBar()
        self.good_cleanup_button = QPushButton("开始自动清理演示")
        good_layout.addWidget(self.good_cleanup_progress)
        good_layout.addWidget(self.good_cleanup_button)
        good_group.setLayout(good_layout)
        demo_layout.addWidget(good_group)

        layout.addLayout(demo_layout)

        # 内存监控
        monitor_group = QGroupBox("内存监控日志")
        monitor_layout = QVBoxLayout()
        self.cleanup_log = QTextEdit()
        self.cleanup_log.setFont(QFont("Courier", 9))
        self.cleanup_log.setMaximumHeight(150)
        monitor_layout.addWidget(self.cleanup_log)
        monitor_group.setLayout(monitor_layout)
        layout.addWidget(monitor_group)

        widget.setLayout(layout)
        parent.addTab(widget, "资源清理错误")

        # 连接信号
        self.bad_cleanup_button.clicked.connect(self._demo_bad_cleanup)
        self.good_cleanup_button.clicked.connect(self._demo_good_cleanup)

    def _create_inheritance_vs_composition_tab(self, parent):
        """创建继承vs组合选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("设计模式对比")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 错误做法：继承QThread执行业务逻辑\n"
            "   • 违反单一职责原则\n"
            "   • 线程管理与业务逻辑混合\n"
            "   • 难以复用和测试\n\n"
            "✅ 正确做法：moveToThread组合模式\n"
            "   • QThread专注线程管理\n"
            "   • Worker专注业务逻辑\n"
            "   • 职责清晰，易于维护"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 对比演示
        demo_layout = QHBoxLayout()

        # 继承模式
        inherit_group = QGroupBox("❌ 继承QThread模式")
        inherit_layout = QVBoxLayout()
        self.inherit_progress = QProgressBar()
        self.inherit_button = QPushButton("开始继承模式演示")
        inherit_layout.addWidget(self.inherit_progress)
        inherit_layout.addWidget(self.inherit_button)
        inherit_group.setLayout(inherit_layout)
        demo_layout.addWidget(inherit_group)

        # 组合模式
        compose_group = QGroupBox("✅ moveToThread组合模式")
        compose_layout = QVBoxLayout()
        self.compose_progress = QProgressBar()
        self.compose_button = QPushButton("开始组合模式演示")
        compose_layout.addWidget(self.compose_progress)
        compose_layout.addWidget(self.compose_button)
        compose_group.setLayout(compose_layout)
        demo_layout.addWidget(compose_group)

        layout.addLayout(demo_layout)

        # 对比日志
        log_group = QGroupBox("设计模式对比日志")
        log_layout = QVBoxLayout()
        self.design_log = QTextEdit()
        self.design_log.setFont(QFont("Courier", 9))
        self.design_log.setMaximumHeight(150)
        log_layout.addWidget(self.design_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "继承vs组合")

        # 连接信号
        self.inherit_button.clicked.connect(self._demo_inheritance_mode)
        self.compose_button.clicked.connect(self._demo_composition_mode)

    def _create_blocking_operation_tab(self, parent):
        """创建阻塞操作错误选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("阻塞操作说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "❌ 错误做法：在主线程中调用wait()阻塞\n"
            "   • 会导致UI冻结\n"
            "   • 用户无法操作界面\n\n"
            "✅ 正确做法：使用超时机制\n"
            "   • 设置合理的超时时间\n"
            "   • 超时后进行适当的处理"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 演示区域
        demo_group = QGroupBox("阻塞操作演示")
        demo_layout = QVBoxLayout()

        self.blocking_checkbox = QCheckBox("启用阻塞操作演示（会冻结UI几秒钟）")
        demo_layout.addWidget(self.blocking_checkbox)

        self.blocking_button = QPushButton("开始阻塞操作演示")
        demo_layout.addWidget(self.blocking_button)

        demo_group.setLayout(demo_layout)
        layout.addWidget(demo_group)

        # 日志
        log_group = QGroupBox("阻塞操作日志")
        log_layout = QVBoxLayout()
        self.blocking_log = QTextEdit()
        self.blocking_log.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.blocking_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "阻塞操作错误")

        # 连接信号
        self.blocking_button.clicked.connect(self._demo_blocking_operation)

    # 演示方法
    def _demo_bad_ui_operation(self):
        """演示错误的UI操作"""
        self._add_ui_log("开始错误UI操作演示...")
        self._add_ui_log("⚠️  警告：在工作线程中直接操作UI可能会导致崩溃")

        # 创建会出错的Worker
        self.bad_worker_cleanup = QThread()
        bad_worker = BadWorker_UI(self.bad_label, self.bad_progress)
        bad_worker.moveToThread(self.bad_worker_cleanup)

        # 建立连接
        self.bad_worker_cleanup.started.connect(bad_worker.run_task)
        bad_worker.finished.connect(self.bad_worker_cleanup.quit)
        bad_worker.finished.connect(self._on_bad_ui_finished)

        # 启动
        self.bad_worker_cleanup.start()
        self.bad_button.setEnabled(False)

    def _demo_good_ui_operation(self):
        """演示正确的UI操作"""
        self._add_ui_log("开始正确UI操作演示...")
        self._add_ui_log("✅ 通过信号槽进行安全的跨线程通信")

        # 创建正确的Worker
        self.good_thread = QThread()
        self.good_worker_signal = GoodWorker_Signal()
        self.good_worker_signal.moveToThread(self.good_thread)

        # 建立信号槽连接
        self.good_thread.started.connect(self.good_worker_signal.run_task)
        self.good_worker_signal.update_text.connect(self.good_label.setText)
        self.good_worker_signal.update_progress.connect(self.good_progress.setValue)
        self.good_worker_signal.finished.connect(self.good_thread.quit)
        self.good_worker_signal.finished.connect(self._on_good_ui_finished)

        # 启动
        self.good_thread.start()
        self.good_button.setEnabled(False)

    def _demo_bad_cleanup(self):
        """演示错误的做法（无清理）"""
        self._add_cleanup_log("开始无清理演示...")
        self._add_cleanup_log("❌ 没有设置清理机制，线程对象不会被删除")

        # 创建没有清理的Worker
        self.bad_thread_cleanup = QThread()
        bad_worker = BadWorker_NoCleanup()
        bad_worker.moveToThread(self.bad_thread_cleanup)

        # 只建立基本连接，没有清理
        self.bad_thread_cleanup.started.connect(bad_worker.run_task)
        bad_worker.progress.connect(self.bad_cleanup_progress.setValue)

        # 启动
        self.bad_thread_cleanup.start()
        self.bad_cleanup_button.setEnabled(False)

    def _demo_good_cleanup(self):
        """演示正确的做法（自动清理）"""
        self._add_cleanup_log("开始自动清理演示...")
        self._add_cleanup_log("✅ 建立完整的清理连接链")

        # 创建正确的Worker
        thread = QThread()
        worker = GoodWorker_Cleanup()
        worker.moveToThread(thread)

        # 建立完整的清理连接链
        thread.started.connect(worker.run_task)
        worker.progress.connect(self.good_cleanup_progress.setValue)
        worker.status_message.connect(self._add_cleanup_log)

        # 清理连接链
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(lambda: self._add_cleanup_log("✅ 资源清理完成"))

        # 启动
        thread.start()
        self.good_cleanup_button.setEnabled(False)

    def _demo_inheritance_mode(self):
        """演示继承QThread模式"""
        self._add_design_log("开始继承QThread模式演示...")
        self._add_design_log("❌ 线程管理与业务逻辑混合")

        # 创建继承QThread的对象
        task_params = {'steps': 100}
        self.bad_thread = BadThread_Inheritance(task_params)

        # 建立连接
        self.bad_thread.progress.connect(self.inherit_progress.setValue)
        self.bad_thread.finished.connect(self._on_inheritance_finished)

        # 启动
        self.bad_thread.start()
        self.inherit_button.setEnabled(False)

    def _demo_composition_mode(self):
        """演示moveToThread组合模式"""
        self._add_design_log("开始moveToThread组合模式演示...")
        self._add_design_log("✅ 职责分离，架构清晰")

        # 创建组合模式
        thread = QThread()
        task_params = {'steps': 100}
        worker = GoodWorker_MoveToThread(task_params)
        worker.moveToThread(thread)

        # 建立连接
        thread.started.connect(worker.execute)
        worker.progress.connect(self.compose_progress.setValue)
        worker.status_message.connect(self._add_design_log)

        # 清理连接
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(lambda: self._add_design_log("✅ 资源清理完成"))

        # 启动
        thread.start()
        self.compose_button.setEnabled(False)

    def _demo_blocking_operation(self):
        """演示阻塞操作"""
        if self.blocking_checkbox.isChecked():
            self._add_blocking_log("开始阻塞操作演示...")
            self._add_blocking_log("⚠️  警告：UI将被冻结几秒钟")

            # 在主线程中执行耗时操作（错误做法）
            self.blocking_button.setEnabled(False)
            time.sleep(3)  # 这会阻塞主线程
            self._add_blocking_log("❌ 阻塞操作完成，UI现在恢复正常")
            self.blocking_button.setEnabled(True)
        else:
            self._add_blocking_log("请勾选复选框以启用阻塞操作演示")

    # 信号处理方法
    def _on_bad_ui_finished(self):
        """错误UI操作完成"""
        self._add_ui_log("❌ 错误演示完成（可能没有崩溃是幸运的）")
        self.bad_button.setEnabled(True)

    def _on_good_ui_finished(self):
        """正确UI操作完成"""
        self._add_ui_log("✅ 正确演示完成，UI更新安全正常")
        self.good_button.setEnabled(True)

    def _on_inheritance_finished(self):
        """继承模式完成"""
        self._add_design_log("❌ 继承模式演示完成")
        self.inherit_button.setEnabled(True)

    # 日志添加方法
    def _add_ui_log(self, message: str):
        """添加UI操作日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.ui_log.append(f"[{timestamp}] {message}")

    def _add_cleanup_log(self, message: str):
        """添加清理日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.cleanup_log.append(f"[{timestamp}] {message}")

    def _add_design_log(self, message: str):
        """添加设计模式日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.design_log.append(f"[{timestamp}] {message}")

    def _add_blocking_log(self, message: str):
        """添加阻塞操作日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.blocking_log.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        # 停止所有可能的线程
        threads_to_stop = [
            self.bad_worker_cleanup, self.bad_thread_cleanup,
            self.bad_thread, self.good_thread
        ]

        for thread in threads_to_stop:
            if thread and thread.isRunning():
                thread.quit()
                if not thread.wait(1000):
                    thread.terminate()
                    thread.wait(500)

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = ComparisonWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()