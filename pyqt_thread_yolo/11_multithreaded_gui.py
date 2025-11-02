#!/usr/bin/env python3
"""
11_multithreaded_gui.py
多线程GUI示例

这个程序演示了如何在PyQt中使用工作线程
执行耗时任务，同时保持GUI的响应性。
"""

import sys
import time
import random
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QLabel, QTextEdit, QProgressBar, QHBoxLayout
)

class BackgroundWorker(QThread):
    """后台工作线程：处理耗时任务"""
    # 定义各种信号
    progress_updated = pyqtSignal(int)     # 进度更新信号
    status_changed = pyqtSignal(str)       # 状态变更信号
    result_ready = pyqtSignal(str)         # 结果就绪信号
    error_occurred = pyqtSignal(str)       # 错误发生信号

    def __init__(self, task_name: str, duration: int):
        super().__init__()
        self.task_name = task_name
        self.duration = duration
        self._running = False
        self._paused = False

    def run(self):
        """执行耗时任务"""
        self._running = True
        self.status_changed.emit(f"开始执行任务: {self.task_name}")

        try:
            # 模拟耗时操作
            for i in range(101):
                if not self._running:
                    self.status_changed.emit("任务被中断")
                    return

                # 检查是否暂停
                while self._paused and self._running:
                    time.sleep(0.1)

                # 更新进度
                self.progress_updated.emit(i)

                # 模拟工作
                time.sleep(self.duration / 100.0)

                # 随机产生错误（10%概率）
                if random.random() < 0.1:
                    raise Exception(f"随机错误发生在 {i}% 进度")

            # 任务完成
            self.result_ready.emit(f"任务 '{self.task_name}' 成功完成！")
            self.status_changed.emit("任务完成")

        except Exception as e:
            self.error_occurred.emit(f"任务失败: {str(e)}")
        finally:
            self._running = False

    def stop(self):
        """停止任务"""
        self._running = False
        self.requestInterruption()

    def pause(self):
        """暂停任务"""
        self._paused = True

    def resume(self):
        """恢复任务"""
        self._paused = False

class MainWindow(QWidget):
    """主窗口：管理后台任务"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("多线程GUI示例")
        self.setGeometry(100, 100, 600, 500)

        # 创建GUI组件
        self.create_widgets()

        # 工作线程
        self.worker = None

        # 设置布局
        self.setup_layout()

        # 连接信号
        self.setup_connections()

    def create_widgets(self):
        """创建GUI组件"""
        # 按钮区域
        self.start_button = QPushButton("开始任务")
        self.pause_button = QPushButton("暂停任务")
        self.stop_button = QPushButton("停止任务")
        self.pause_button.setEnabled(False)
        self.stop_button.setEnabled(False)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)

        # 状态标签
        self.status_label = QLabel("状态: 等待开始")

        # 任务选择
        self.task_combo = [f"数据处理任务{i}" for i in range(1, 6)]
        self.current_task_index = 0

        # 结果显示
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMaximumHeight(200)

    def setup_layout(self):
        """设置布局"""
        layout = QVBoxLayout()

        # 按钮布局
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.pause_button)
        button_layout.addWidget(self.stop_button)

        # 添加所有组件到主布局
        layout.addLayout(button_layout)
        layout.addWidget(QLabel("任务进度:"))
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)
        layout.addWidget(QLabel("执行日志:"))
        layout.addWidget(self.result_text)

        self.setLayout(layout)

    def setup_connections(self):
        """建立信号槽连接"""
        self.start_button.clicked.connect(self.start_task)
        self.pause_button.clicked.connect(self.toggle_pause)
        self.stop_button.clicked.connect(self.stop_task)

    def start_task(self):
        """开始任务"""
        # 选择任务
        task_name = self.task_combo[self.current_task_index]
        self.current_task_index = (self.current_task_index + 1) % len(self.task_combo)

        # 创建工作线程
        self.worker = BackgroundWorker(
            task_name=task_name,
            duration=random.randint(3, 8)
        )

        # 连接工作线程的信号
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.status_changed.connect(self.update_status)
        self.worker.result_ready.connect(self.show_result)
        self.worker.error_occurred.connect(self.show_error)
        self.worker.finished.connect(self.task_finished)

        # 启动任务
        self.worker.start()

        # 更新UI状态
        self.start_button.setEnabled(False)
        self.pause_button.setEnabled(True)
        self.stop_button.setEnabled(True)
        self.progress_bar.setValue(0)
        self.result_text.clear()

        self.append_log(f"开始执行: {task_name}")

    def toggle_pause(self):
        """切换暂停状态"""
        if self.worker and self.worker.isRunning():
            if self.worker._paused:
                self.worker.resume()
                self.pause_button.setText("暂停任务")
                self.append_log("任务已恢复")
            else:
                self.worker.pause()
                self.pause_button.setText("恢复任务")
                self.append_log("任务已暂停")

    def stop_task(self):
        """停止任务"""
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.status_label.setText("状态: 正在停止任务...")
            self.append_log("正在停止任务...")

    def update_progress(self, value):
        """更新进度条（在主线程中执行）"""
        self.progress_bar.setValue(value)
        if value % 10 == 0:  # 每10%更新一次日志
            self.append_log(f"进度: {value}%")

    def update_status(self, status):
        """更新状态标签（在主线程中执行）"""
        self.status_label.setText(f"状态: {status}")
        self.append_log(f"状态: {status}")

    def show_result(self, result):
        """显示结果（在主线程中执行）"""
        self.append_log(f"✅ 成功: {result}")

    def show_error(self, error):
        """显示错误（在主线程中执行）"""
        self.append_log(f"❌ 错误: {error}")

    def task_finished(self):
        """任务完成处理（在主线程中执行）"""
        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.stop_button.setEnabled(False)
        self.pause_button.setText("暂停任务")
        self.status_label.setText("状态: 任务结束")

        self.append_log("="*50)
        self.append_log("任务线程已结束，可以开始新任务")

    def append_log(self, message):
        """添加日志信息"""
        timestamp = time.strftime("%H:%M:%S")
        self.result_text.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.result_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭事件"""
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(1000)  # 等待1秒
        super().closeEvent(event)

def main():
    """主函数"""
    print("=== 多线程GUI示例程序 ===")
    print("这个程序演示了如何在PyQt中使用工作线程")
    print("保持GUI响应性的同时执行耗时任务\n")

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 点击'开始任务'启动后台任务")
    print("2. 观察进度条实时更新")
    print("3. 可以暂停/恢复任务执行")
    print("4. 点击'停止任务'强制结束")
    print("5. 观察日志输出了解执行过程")
    print("6. 关闭窗口退出程序\n")

    print("=== 程序已启动 ===\n")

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