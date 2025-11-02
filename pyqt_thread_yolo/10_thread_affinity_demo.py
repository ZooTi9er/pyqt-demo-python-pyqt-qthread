#!/usr/bin/env python3
"""
10_thread_affinity_demo.py
线程亲和性演示

这个程序演示了PyQt中的线程亲和性概念，
理解QObject对象与线程的关系。
"""

import sys
import time
from PyQt5.QtCore import QThread, pyqtSignal, QObject, QTimer
from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

class Worker(QObject):
    """工作对象：演示线程亲和性"""
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        print(f"Worker创建时的亲和线程: {self.thread()}")

    def do_work(self):
        """执行工作"""
        print(f"[Worker] do_work() 执行线程: {self.thread()}")
        time.sleep(1)  # 模拟工作
        print(f"[Worker] 即将发射finished信号")
        self.finished.emit()

class WorkerThread(QThread):
    """工作线程：包含Worker对象"""
    completed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.worker = None
        print(f"WorkerThread创建时的亲和线程: {self.thread()}")

    def run(self):
        """运行工作线程"""
        print(f"[WorkerThread] run() 执行线程: {self.thread()}")

        # 在工作线程中创建Worker对象
        self.worker = Worker()
        print(f"[WorkerThread] 在工作线程run()中，Worker的亲和线程: {self.worker.thread()}")
        print(f"[WorkerThread] 在工作线程run()中，WorkerThread的亲和线程: {self.thread()}")

        # 连接信号
        self.worker.finished.connect(self.on_worker_finished)
        print(f"[WorkerThread] 信号连接完成，将在{self.thread()}中执行槽函数")

        # 执行工作
        self.worker.do_work()

    def on_worker_finished(self):
        """Worker完成处理"""
        print(f"[WorkerThread] on_worker_finished() 执行线程: {self.thread()}")
        print(f"[WorkerThread] Worker在工作线程中完成")
        self.completed.emit()

class MainThreadWorker(QObject):
    """主线程工作对象"""
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        print(f"MainThreadWorker创建时的亲和线程: {self.thread()}")

    def do_work(self):
        """执行工作"""
        print(f"[MainThreadWorker] do_work() 执行线程: {self.thread()}")
        time.sleep(1)  # 模拟工作
        print(f"[MainThreadWorker] 即将发射finished信号")
        self.finished.emit()

class MainWindow(QWidget):
    """主窗口：接收工作线程的信号"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("线程亲和性演示")
        self.setGeometry(100, 100, 500, 400)

        self.label = QLabel("检查控制台输出", self)
        self.label.setWordWrap(True)
        self.label.setStyleSheet("QLabel { background-color: #f0f0f0; padding: 10px; border: 1px solid #ccc; }")

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        self.setLayout(layout)

        print(f"[MainWindow] 创建于线程: {self.thread()}")

        # 创建工作线程
        self.thread = WorkerThread()
        self.thread.completed.connect(self.on_thread_completed)

        # 创建主线程工作对象
        self.main_thread_worker = MainThreadWorker()
        self.main_thread_worker.finished.connect(self.on_main_thread_worker_finished)

        # 使用QTimer延迟执行，确保GUI完全初始化
        QTimer.singleShot(100, self.start_demo)

    def start_demo(self):
        """开始演示"""
        print("\n=== 开始线程亲和性演示 ===\n")

        print("1. 启动工作线程...")
        self.thread.start()

        # 延迟执行主线程工作，避免干扰
        QTimer.singleShot(2000, self.start_main_thread_work)

    def start_main_thread_work(self):
        """启动主线程工作"""
        print("\n2. 在主线程中执行工作...")
        self.main_thread_worker.do_work()

    def on_thread_completed(self):
        """接收工作线程信号的槽函数"""
        print(f"[MainWindow] on_thread_completed() 执行线程: {self.thread()}")
        print("工作线程任务完成！")

        # 更新GUI（在主线程中）
        self.update_label("工作线程任务完成！\n\n" + self.get_current_info())

    def on_main_thread_worker_finished(self):
        """接收主线程工作对象信号的槽函数"""
        print(f"[MainWindow] on_main_thread_worker_finished() 执行线程: {self.thread()}")
        print("主线程工作完成！")

        # 更新GUI（在主线程中）
        self.update_label("主线程工作完成！\n\n" + self.get_current_info())

    def update_label(self, message):
        """更新标签显示"""
        self.label.setText(message)

    def get_current_info(self):
        """获取当前信息"""
        return (f"当前线程信息:\n"
                f"主窗口线程: {self.thread()}\n"
                f"工作线程状态: {'运行中' if self.thread.isRunning() else '已完成'}\n\n"
                f"观察要点:\n"
                f"• QObject对象创建时的线程亲和性\n"
                f"• 槽函数在接收者对象所在线程执行\n"
                f"• 线程间信号传递的机制")

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("\n[MainWindow] 窗口即将关闭")
        if self.thread.isRunning():
            print("[MainWindow] 等待工作线程完成...")
            self.thread.quit()
            self.thread.wait(1000)
        super().closeEvent(event)

def main():
    """主函数"""
    print("=== 线程亲和性演示程序 ===")
    print("这个程序演示了PyQt中QObject的线程亲和性概念")
    print("理解对象与线程的关系，以及信号槽的执行线程\n")

    app = QApplication(sys.argv)

    # 设置主线程名称
    QThread.currentThread().setObjectName("MainThread")
    print(f"主线程对象: {QThread.currentThread()}")
    print(f"主线程名称: {QThread.currentThread().objectName()}")

    window = MainWindow()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 观察控制台输出，了解对象创建和线程关系")
    print("2. 注意信号槽在不同线程中的执行情况")
    print("3. 理解线程亲和性的重要性")
    print("4. 关闭窗口退出程序\n")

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