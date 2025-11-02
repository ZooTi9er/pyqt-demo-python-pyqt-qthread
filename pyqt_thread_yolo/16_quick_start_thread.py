#!/usr/bin/env python3
"""
16_quick_start_thread.py
3分钟快速开始多线程示例

这个程序提供了一个简单易理解的多线程示例，
帮助初学者快速入门PyQt多线程编程。
"""

import sys
import time
import random
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QTextEdit
)

class WorkerThread(QThread):
    """工作线程：执行耗时任务"""
    # 定义信号
    progress_updated = pyqtSignal(int)     # 进度更新信号
    task_finished = pyqtSignal(str)       # 任务完成信号
    error_occurred = pyqtSignal(str)       # 错误信号

    def __init__(self, task_name):
        super().__init__()
        self.task_name = task_name
        self._running = True

    def run(self):
        """执行耗时任务"""
        print(f"[工作线程] 开始执行任务: {self.task_name}")

        try:
            # 模拟一个5步的耗时任务
            for i in range(1, 6):
                if not self._running:
                    print(f"[工作线程] 任务被中断")
                    return

                # 模拟耗时操作
                time.sleep(1)  # 每步耗时1秒

                # 发射进度信号
                progress = i * 20  # 20%, 40%, 60%, 80%, 100%
                print(f"[工作线程] 完成步骤 {i}/5，进度: {progress}%")
                self.progress_updated.emit(progress)

            # 任务完成
            result = f"任务 '{self.task_name}' 成功完成！"
            print(f"[工作线程] {result}")
            self.task_finished.emit(result)

        except Exception as e:
            error_msg = f"任务失败: {str(e)}"
            print(f"[工作线程] {error_msg}")
            self.error_occurred.emit(error_msg)

    def stop(self):
        """停止任务"""
        print(f"[工作线程] 收到停止信号")
        self._running = False
        self.requestInterruption()

class QuickStartWindow(QWidget):
    """快速开始窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt 多线程快速开始")
        self.setGeometry(100, 100, 450, 350)

        # 创建GUI组件
        self.create_widgets()

        # 设置布局
        self.setup_layout()

        # 连接信号
        self.setup_connections()

        # 工作线程
        self.worker = None

        print("[主窗口] 窗口创建完成")

    def create_widgets(self):
        """创建GUI组件"""
        # 标题
        self.title_label = QLabel("PyQt 多线程快速开始示例")
        self.title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")

        # 说明文字
        self.info_label = QLabel("点击下方按钮启动后台任务，GUI保持响应！")

        # 控制按钮
        self.start_button = QPushButton("启动工作线程")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)

        self.stop_button = QPushButton("停止任务")
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                text-align: center;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: #27ae60;
                border-radius: 3px;
            }
        """)

        # 状态显示
        self.status_label = QLabel("状态: 等待开始")
        self.status_label.setStyleSheet("color: #7f8c8d; font-style: italic;")

        # 日志显示
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        self.log_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: #f8f9fa;
                font-family: monospace;
                font-size: 12px;
            }
        """)

    def setup_layout(self):
        """设置布局"""
        layout = QVBoxLayout()

        # 添加组件
        layout.addWidget(self.title_label)
        layout.addWidget(self.info_label)
        layout.addSpacing(10)

        # 按钮布局
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        layout.addLayout(button_layout)

        layout.addSpacing(10)
        layout.addWidget(QLabel("任务进度:"))
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)
        layout.addSpacing(10)
        layout.addWidget(QLabel("执行日志:"))
        layout.addWidget(self.log_text)

        self.setLayout(layout)

    def setup_connections(self):
        """建立信号槽连接"""
        print("[主窗口] 建立信号槽连接")

        # 按钮点击信号
        self.start_button.clicked.connect(self.start_task)
        self.stop_button.clicked.connect(self.stop_task)

    def start_task(self):
        """启动任务"""
        print("\n[主窗口] 用户点击启动按钮")

        # 禁用开始按钮，启用停止按钮
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        # 重置UI状态
        self.progress_bar.setValue(0)
        self.status_label.setText("状态: 任务进行中...")
        self.log_text.clear()

        # 创建工作线程
        task_names = ["数据处理", "文件分析", "图像处理", "网络请求", "计算任务"]
        task_name = random.choice(task_names)
        self.worker = WorkerThread(task_name)

        # 连接工作线程信号
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.task_finished.connect(self.task_completed)
        self.worker.error_occurred.connect(self.task_error)
        self.worker.finished.connect(self.worker_finished)

        # 启动工作线程
        print(f"[主窗口] 启动工作线程: {task_name}")
        self.worker.start()

        self.append_log(f"🚀 开始任务: {task_name}")
        self.append_log("⏳ 工作线程已启动")

    def stop_task(self):
        """停止任务"""
        print("[主窗口] 用户点击停止按钮")

        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.append_log("⏹️ 正在停止任务...")
            self.status_label.setText("状态: 正在停止任务...")

    def update_progress(self, value):
        """更新进度（在主线程中执行）"""
        print(f"[主窗口] 更新进度: {value}%")
        self.progress_bar.setValue(value)
        self.append_log(f"📊 进度更新: {value}%")

    def task_completed(self, result):
        """任务完成（在主线程中执行）"""
        print(f"[主窗口] 任务完成: {result}")
        self.append_log(f"✅ {result}")
        self.status_label.setText("状态: 任务完成")

    def task_error(self, error):
        """任务错误（在主线程中执行）"""
        print(f"[主窗口] 任务错误: {error}")
        self.append_log(f"❌ {error}")
        self.status_label.setText("状态: 任务失败")

    def worker_finished(self):
        """工作线程结束处理（在主线程中执行）"""
        print("[主窗口] 工作线程结束")

        # 恢复按钮状态
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

        if self.status_label.text() == "状态: 任务进行中...":
            self.status_label.setText("状态: 任务被中断")

        self.append_log("🏁 工作线程已结束")
        self.append_log("=" * 40)

        # 清理工作线程引用
        self.worker = None

    def append_log(self, message):
        """添加日志信息"""
        import time
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("\n[主窗口] 窗口即将关闭")

        # 确保工作线程正确停止
        if self.worker and self.worker.isRunning():
            print("[主窗口] 停止工作线程...")
            self.worker.stop()
            self.worker.wait(1000)

        super().closeEvent(event)

def main():
    """主函数"""
    print("=== PyQt 多线程快速开始示例 ===")
    print("这个程序演示了如何在PyQt中使用多线程")
    print("保持GUI响应性的同时执行耗时任务\n")

    app = QApplication(sys.argv)

    window = QuickStartWindow()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 点击'启动工作线程'按钮开始任务")
    print("2. 观察进度条实时更新")
    print("3. GUI保持响应，可以移动窗口")
    print("4. 可以点击'停止任务'按钮中断执行")
    print("5. 查看日志了解执行过程")
    print("6. 关闭窗口退出程序\n")

    print("=== 关键概念 ===")
    print("• QThread - PyQt的线程类")
    print("• pyqtSignal - 线程间安全通信")
    print("• 信号槽机制 - 跨线程数据传递")
    print("• 主线程 - 负责GUI更新")
    print("• 工作线程 - 执行耗时任务")

    print("\n=== 程序已启动，等待用户操作 ===\n")

    try:
        result = app.exec_()
        print(f"\n=== 程序正常退出，退出码: {result} ===")
        return result
    except KeyboardInterrupt:
        print("\n=== 程序被用户中断 ===")
        return 1
    except Exception as e:
        print(f"\n=== 程序异常退出: {e} ===")
        return 1

if __name__ == "__main__":
    sys.exit(main())