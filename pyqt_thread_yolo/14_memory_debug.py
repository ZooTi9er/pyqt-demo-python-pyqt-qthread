#!/usr/bin/env python3
"""
14_memory_debug.py
内存调试工具

这个程序演示了如何监控和管理多线程应用中的内存使用，
检测资源泄漏和对象生命周期问题。
"""

import sys
import gc
import weakref
import time
from PyQt5.QtCore import QObject, QThread, pyqtSignal
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QTextEdit

class ResourceTracker:
    """资源跟踪器"""
    def __init__(self):
        self.objects = weakref.WeakSet()
        self.threads = weakref.WeakSet()
        self.creation_times = weakref.WeakKeyDictionary()
        self.destruction_times = {}

    def track_object(self, obj):
        """跟踪对象"""
        self.objects.add(obj)
        self.creation_times[obj] = time.time()
        print(f"[跟踪器] 创建对象: {type(obj).__name__} "
              f"(ID: {id(obj)}, 名称: {getattr(obj, 'objectName', lambda: 'unnamed')()})")

    def track_thread(self, thread):
        """跟踪线程"""
        self.threads.add(thread)
        print(f"[跟踪器] 跟踪线程: {thread.objectName() if hasattr(thread, 'objectName') else 'unnamed'} "
              f"(ID: {id(thread)})")

    def on_object_destroyed(self, obj):
        """对象销毁时的回调"""
        self.destruction_times[obj] = time.time()
        creation_time = self.creation_times.get(obj, 0)
        if creation_time > 0:
            lifetime = time.time() - creation_time
            print(f"[跟踪器] 销毁对象: {type(obj).__name__} "
                  f"(ID: {id(obj)}, 生命周期: {lifetime:.2f}s)")

    def report(self):
        """生成报告"""
        print("\n" + "="*60)
        print("                 资源使用报告")
        print("="*60)

        print(f"\n📊 存活统计:")
        print(f"  存活对象数: {len(self.objects)}")
        print(f"  存活线程数: {len(self.threads)}")

        print(f"\n📋 存活对象详情:")
        for obj in list(self.objects):
            name = getattr(obj, 'objectName', lambda: 'unnamed')()
            creation_time = self.creation_times.get(obj, 0)
            age = time.time() - creation_time if creation_time > 0 else 0
            print(f"  - {type(obj).__name__}: {name} (存活 {age:.2f}s)")

        print(f"\n🧵 存活线程详情:")
        for thread in list(self.threads):
            name = thread.objectName() if hasattr(thread, 'objectName') else 'unnamed'
            status = "运行中" if thread.isRunning() else "已停止"
            print(f"  - {name}: {status}")

        # 内存统计
        print(f"\n💾 内存统计:")
        print(f"  GC收集对象数: {len(gc.get_objects())}")
        print(f"  GC收集阈值: {gc.get_threshold()}")

        print("="*60)

# 全局资源跟踪器
tracker = ResourceTracker()

class TrackedWorker(QObject):
    """被跟踪的工作对象"""
    started = pyqtSignal()
    finished = pyqtSignal()

    def __init__(self, name):
        super().__init__()
        self.setObjectName(name)
        tracker.track_object(self)
        print(f"创建工作对象: {name} (线程: {self.thread()})")

    def do_work(self):
        """执行工作"""
        print(f"工作对象 {self.objectName()} 开始工作")
        self.started.emit()
        # 模拟工作
        QThread.msleep(1000)
        print(f"工作对象 {self.objectName()} 完成工作")
        self.finished.emit()

    def __del__(self):
        """析构函数"""
        print(f"销毁工作对象: {self.objectName()}")
        tracker.on_object_destroyed(self)

class TrackedThread(QThread):
    """被跟踪的线程"""
    completed = pyqtSignal()

    def __init__(self, name):
        super().__init__()
        self.setObjectName(name)
        tracker.track_thread(self)
        self.worker = None
        print(f"创建线程: {name}")

    def run(self):
        """运行线程"""
        print(f"线程 {self.objectName()} 开始运行")

        # 创建工作对象
        self.worker = TrackedWorker(f"{self.objectName()}_Worker")
        self.worker.moveToThread(self)

        # 连接信号
        self.worker.started.connect(lambda: print(f"工作对象 {self.worker.objectName()} 已启动"))
        self.worker.finished.connect(self.on_work_finished)

        # 执行工作
        self.worker.do_work()

    def on_work_finished(self):
        """工作完成"""
        print(f"线程 {self.objectName()} 中的工作完成")
        self.completed.emit()

    def __del__(self):
        """析构函数"""
        print(f"销毁线程: {self.objectName()}")
        tracker.on_object_destroyed(self)

class MemoryDebugWindow(QWidget):
    """内存调试窗口"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("内存调试工具")
        self.setGeometry(100, 100, 500, 400)

        # GUI组件
        self.create_button = QPushButton("创建工作线程")
        self.cleanup_button = QPushButton("强制清理")
        self.report_button = QPushButton("生成报告")
        self.gc_button = QPushButton("手动垃圾回收")
        self.status_label = QLabel("状态: 就绪")
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.create_button)
        layout.addWidget(self.cleanup_button)
        layout.addWidget(self.report_button)
        layout.addWidget(self.gc_button)
        layout.addWidget(self.status_label)
        layout.addWidget(self.log_text)
        self.setLayout(layout)

        # 连接信号
        self.setup_connections()

        self.threads = []
        self.thread_counter = 0

    def setup_connections(self):
        """建立信号连接"""
        self.create_button.clicked.connect(self.create_worker)
        self.cleanup_button.clicked.connect(self.force_cleanup)
        self.report_button.clicked.connect(self.generate_report)
        self.gc_button.clicked.connect(self.manual_gc)

    def create_worker(self):
        """创建工作线程"""
        self.thread_counter += 1
        thread = TrackedThread(f"WorkerThread-{self.thread_counter}")
        thread.completed.connect(self.on_thread_completed)
        self.threads.append(thread)
        thread.start()

        self.status_label.setText(f"状态: 创建了 {len(self.threads)} 个线程")
        self.log_text.append(f"创建线程: WorkerThread-{self.thread_counter}")

    def on_thread_completed(self):
        """线程完成"""
        self.log_text.append("工作线程完成")

    def force_cleanup(self):
        """强制清理"""
        print("\n=== 强制清理 ===")
        self.log_text.append("开始强制清理...")

        # 等待所有线程完成
        for thread in self.threads:
            if thread.isRunning():
                thread.quit()
                thread.wait(1000)  # 等待1秒

        # 清理引用
        self.threads.clear()

        # 手动触发垃圾回收
        collected = gc.collect()
        print(f"垃圾回收清理了 {collected} 个对象")

        self.status_label.setText("状态: 清理完成")
        self.log_text.append(f"清理完成，垃圾回收了 {collected} 个对象")

    def manual_gc(self):
        """手动垃圾回收"""
        print("\n=== 手动垃圾回收 ===")
        before_count = len(gc.get_objects())
        collected = gc.collect()
        after_count = len(gc.get_objects())

        self.log_text.append(f"垃圾回收: 清理了 {collected} 个对象")
        self.log_text.append(f"对象数量: {before_count} -> {after_count}")

    def generate_report(self):
        """生成资源报告"""
        tracker.report()
        self.status_label.setText("状态: 报告已生成")

    def closeEvent(self, event):
        """窗口关闭事件"""
        print("\n=== 窗口关闭，清理资源 ===")
        self.force_cleanup()
        event.accept()

def monitor_memory():
    """内存监控函数"""
    def memory_monitor():
        import psutil
        import os

        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()

        print(f"\n📈 内存使用情况:")
        print(f"  RSS (物理内存): {memory_info.rss / 1024 / 1024:.2f} MB")
        print(f"  VMS (虚拟内存): {memory_info.vms / 1024 / 1024:.2f} MB")
        print(f"  内存百分比: {process.memory_percent():.1f}%")

    try:
        memory_monitor()
    except ImportError:
        print("psutil 库未安装，无法显示详细内存信息")

def main():
    """主函数"""
    print("=== 内存调试工具 ===")
    print("这个程序演示了如何监控和管理多线程应用的内存使用")
    print("检测资源泄漏和对象生命周期问题\n")

    app = QApplication(sys.argv)

    window = MemoryDebugWindow()
    window.show()

    print("=== 使用说明 ===")
    print("1. 点击'创建工作线程'创建新的工作线程")
    print("2. 点击'生成报告'查看资源使用情况")
    print("3. 点击'手动垃圾回收'触发垃圾回收")
    print("4. 点击'强制清理'清理所有资源")
    print("5. 观察控制台输出了解对象生命周期")
    print("6. 关闭窗口退出程序\n")

    print("=== 程序已启动 ===\n")

    # 显示初始内存状态
    monitor_memory()

    try:
        result = app.exec_()
        print(f"\n=== 程序正常退出，退出码: {result} ===")

        # 最终清理
        print("执行最终清理...")
        final_collected = gc.collect()
        print(f"最终垃圾回收清理了 {final_collected} 个对象")

        return result
    except KeyboardInterrupt:
        print("\n=== 程序被用户中断 ===")
        return 1
    except Exception as e:
        print(f"\n=== 程序异常退出: {e} ===")
        return 1

if __name__ == "__main__":
    sys.exit(main())