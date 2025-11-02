#!/usr/bin/env python3
"""
13_debug_signals.py
多线程调试工具

这个程序演示了如何调试多线程应用中的信号槽连接问题，
提供详细的调试信息和诊断工具。
"""

import sys
import time
from PyQt5.QtCore import QObject, pyqtSignal, QThread
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel

class DebugWorker(QObject):
    """带有调试信息的工作线程"""
    # 信号定义
    progress = pyqtSignal(int, str)  # 进度 + 调试信息
    finished = pyqtSignal(str)       # 结果 + 调试信息
    error = pyqtSignal(str)          # 错误信息

    def __init__(self):
        super().__init__()
        self.debug_info = []
        self.setObjectName("DebugWorker")

    def add_debug_info(self, message):
        """添加调试信息"""
        thread_name = QThread.currentThread().objectName() or "Unknown"
        timestamp = time.strftime("%H:%M:%S")
        thread_id = int.from_bytes(id(QThread.currentThread()), 'big') & 0xffffffff
        debug_msg = f"[{timestamp}][{thread_name}:{thread_id}] {message}"
        self.debug_info.append(debug_msg)
        print(debug_msg)  # 控制台输出

    def do_work(self):
        """执行工作并记录调试信息"""
        self.add_debug_info("开始执行工作")
        self.add_debug_info(f"Worker对象亲和线程: {self.thread()}")

        try:
            for i in range(5):
                self.add_debug_info(f"执行步骤 {i+1}")

                # 发射进度信号
                self.add_debug_info(f"即将发射进度信号: {i+1}")
                self.progress.emit(i+1, f"完成步骤 {i+1}")
                self.add_debug_info(f"进度信号已发射")

                # 模拟工作
                time.sleep(0.5)

            self.add_debug_info("工作执行完成")
            result = "工作成功完成"
            self.add_debug_info(f"即将发射完成信号: {result}")
            self.finished.emit(result)
            self.add_debug_info("完成信号已发射")

        except Exception as e:
            error_msg = f"工作失败: {str(e)}"
            self.add_debug_info(f"即将发射错误信号: {error_msg}")
            self.error.emit(error_msg)
            self.add_debug_info("错误信号已发射")

    def get_debug_info(self):
        """获取调试信息"""
        return self.debug_info.copy()

class DebugWindow(QWidget):
    """带有调试功能的窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("多线程调试工具")
        self.setGeometry(100, 100, 600, 500)
        self.setObjectName("DebugWindow")

        # GUI组件
        self.start_button = QPushButton("开始调试")
        self.status_label = QLabel("状态: 等待开始")
        self.debug_text = QLabel("调试信息将显示在控制台和下方")
        self.debug_text.setWordWrap(True)
        self.debug_text.setStyleSheet("QLabel { background-color: #f5f5f5; padding: 10px; border: 1px solid #ccc; }")

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.start_button)
        layout.addWidget(self.status_label)
        layout.addWidget(self.debug_text)
        self.setLayout(layout)

        # 工作线程
        self.worker = DebugWorker()
        self.worker_thread = QThread()
        self.worker_thread.setObjectName("WorkerThread")

        # 连接信号
        self.setup_connections()

        # 设置线程名称便于调试
        print(f"主窗口创建，线程: {QThread.currentThread().objectName()}")

    def setup_connections(self):
        """建立信号连接并添加调试信息"""
        print("\n=== 建立信号连接 ===")

        # 检查按钮连接
        self.start_button.clicked.connect(self.start_work)
        print("✓ 按钮点击信号已连接")

        # 检查工作线程信号连接
        self.worker.progress.connect(self.on_progress)
        print("✓ 进度信号已连接")

        self.worker.finished.connect(self.on_finished)
        print("✓ 完成信号已连接")

        self.worker.error.connect(self.on_error)
        print("✓ 错误信号已连接")

        # 检查线程信号连接
        self.worker_thread.started.connect(self.on_thread_started)
        print("✓ 线程启动信号已连接")

        self.worker_thread.finished.connect(self.on_thread_finished)
        print("✓ 线程完成信号已连接")

        # 验证信号连接状态
        self.verify_signal_connections()

        print("=== 所有信号连接完成 ===\n")

    def verify_signal_connections(self):
        """验证信号连接状态"""
        print("\n--- 信号连接验证 ---")

        # 检查按钮信号
        button_receivers = self.start_button.receivers(self.start_button.clicked)
        print(f"按钮点击信号接收者数量: {button_receivers}")

        # 检查工作线程信号
        progress_receivers = self.worker.progress.receivers(self.worker.progress)
        finished_receivers = self.worker.finished.receivers(self.worker.finished)
        error_receivers = self.worker.error.receivers(self.worker.error)

        print(f"进度信号接收者数量: {progress_receivers}")
        print(f"完成信号接收者数量: {finished_receivers}")
        print(f"错误信号接收者数量: {error_receivers}")

        # 检查线程信号
        started_receivers = self.worker_thread.receivers(self.worker_thread.started)
        finished_receivers = self.worker_thread.receivers(self.worker_thread.finished)

        print(f"线程启动信号接收者数量: {started_receivers}")
        print(f"线程完成信号接收者数量: {finished_receivers}")

        print("--- 信号连接验证完成 ---\n")

    def start_work(self):
        """开始工作"""
        print("\n=== 开始工作 ===")
        print(f"主线程: {QThread.currentThread().objectName()}")
        print(f"工作线程: {self.worker_thread.objectName()}")
        print(f"Worker对象亲和性: {self.worker.thread()}")

        self.start_button.setEnabled(False)
        self.status_label.setText("状态: 工作进行中...")
        self.debug_text.clear()

        # 将工作对象移动到工作线程
        print("将Worker对象移动到工作线程")
        self.worker.moveToThread(self.worker_thread)

        # 启动工作线程
        print("启动工作线程")
        self.worker_thread.start()

        # 在工作线程中执行工作
        QThread.currentThread().msleep(100)  # 确保线程启动
        print("在工作线程中执行工作")
        self.worker.do_work()

    def on_progress(self, value, message):
        """处理进度信号"""
        current_thread = QThread.currentThread()
        print(f"\n[主线程] 接收到进度信号: {value} - {message}")
        print(f"[主线程] 当前线程: {current_thread.objectName()}")
        print(f"[主线程] 槽函数执行线程: {self.thread()}")
        print(f"[主线程] 发送者线程: {self.sender().thread() if self.sender() else 'Unknown'}")

        self.status_label.setText(f"状态: {message}")
        self.debug_text.setText(f"进度: {value}/5\n{message}")

    def on_finished(self, result):
        """处理完成信号"""
        print(f"\n[主线程] 接收到完成信号: {result}")
        print(f"[主线程] 当前线程: {QThread.currentThread().objectName()}")
        print(f"[主线程] 槽函数执行线程: {self.thread()}")

        self.status_label.setText(f"状态: {result}")
        self.debug_text.setText(f"✅ {result}")
        self.start_button.setEnabled(True)

        # 显示调试信息摘要
        debug_info = self.worker.get_debug_info()
        print(f"\n[主线程] 调试信息摘要:")
        for info in debug_info[-3:]:  # 显示最后3条
            print(f"  {info}")

    def on_error(self, error_msg):
        """处理错误信号"""
        print(f"\n[主线程] 接收到错误信号: {error_msg}")
        print(f"[主线程] 当前线程: {QThread.currentThread().objectName()}")
        print(f"[主线程] 槽函数执行线程: {self.thread()}")

        self.status_label.setText(f"状态: {error_msg}")
        self.debug_text.setText(f"❌ {error_msg}")
        self.start_button.setEnabled(True)

    def on_thread_started(self):
        """线程启动处理"""
        print(f"[线程处理] 工作线程已启动")
        print(f"[线程处理] 工作线程对象: {self.worker_thread}")

    def on_thread_finished(self):
        """线程完成处理"""
        print(f"\n[线程处理] 工作线程已完成")
        print(f"[线程处理] 正在清理线程资源")

        # 清理线程
        self.worker_thread.quit()
        self.worker_thread.wait()
        print(f"[线程处理] 线程资源已清理")

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("\n[主窗口] 窗口即将关闭")

        # 确保线程正确清理
        if self.worker_thread.isRunning():
            print("[主窗口] 等待工作线程完成...")
            self.worker_thread.quit()
            self.worker_thread.wait(1000)

        print("[主窗口] 程序退出")
        super().closeEvent(event)

def main():
    """主函数"""
    print("=== 多线程调试工具 ===")
    print("这个程序演示了如何调试多线程应用")
    print("提供详细的信号槽连接和线程信息\n")

    app = QApplication(sys.argv)

    # 设置主线程名称
    QThread.currentThread().setObjectName("MainThread")
    print(f"主线程设置: {QThread.currentThread().objectName()}")

    window = DebugWindow()
    window.show()

    print("\n=== 使用说明 ===")
    print("1. 观察控制台输出的详细调试信息")
    print("2. 注意信号槽的连接和执行过程")
    print("3. 理解线程亲和性和信号传递机制")
    print("4. 检查GUI更新是否在主线程执行")
    print("5. 关闭窗口退出程序\n")

    print("=== 程序已启动，等待用户操作 ===\n")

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