#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第零章示例 3：threading vs QThread 对比分析
理解两种线程实现的本质差异和平滑迁移路径

这个示例将详细对比：
1. threading.Thread 和 QThread 的关系（重要：没有继承关系！）
2. 两种实现的设计理念差异
3. 回调函数 vs 信号槽机制的对比
4. 从 threading 到 QThread 的迁移策略
5. 何时选择哪种实现方式

运行这个示例：
python 2_threading_vs_qthread.py
"""

import sys
import time
import threading
import queue
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QTextEdit, QProgressBar, QGroupBox)
from PyQt5.QtCore import QThread, pyqtSignal, QObject, QTimer, Qt

class ThreadingVsQThreadDemo:
    """threading vs QThread 对比演示类"""

    def __init__(self):
        print("🎓 第零章示例 3：threading vs QThread 对比分析")
        print("=" * 60)
        print("理解两种线程实现的本质差异")
        print("=" * 60)

    def demonstrate_relationship(self):
        """演示 threading 和 QThread 的关系"""
        print("\n🔍 threading 和 QThread 的关系分析")
        print("-" * 40)

        print("❌ 错误认知：很多人认为 QThread 继承自 threading.Thread")
        print("✅ 正确认知：两者完全没有继承关系！")
        print()

        print("📊 关系对比：")
        print("┌─────────────────┐    ┌─────────────────┐")
        print("│ Python 标准库    │    │   PyQt/Qt 框架  │")
        print("│                 │    │                 │")
        print("│ threading.Thread│    │     QThread     │")
        print("└─────────────────┘    └─────────────────┘")
        print("         ↑                           ↑")
        print("    通用多线程实现              GUI专用线程实现")
        print("         │                           │")
        print("    无继承关系 ──────────────────┘")
        print()

        # 验证继承关系
        print("🔬 代码验证：")
        print("```python")
        print("import threading")
        print("from PyQt5.QtCore import QThread")
        print("print(issubclass(QThread, threading.Thread))  # False")
        print("print(issubclass(threading.Thread, QThread))  # False")
        print("```")
        print()

        print("💡 关键结论：")
        print("- threading.Thread 是 Python 标准库的通用线程实现")
        print("- QThread 是 Qt 框架专门为 GUI 应用设计的线程类")
        print("- 两者设计理念不同，适用于不同的场景")

    def demonstrate_design_philosophy(self):
        """演示设计理念差异"""
        print("\n🎯 设计理念对比")
        print("-" * 40)

        print("📋 threading.Thread 设计理念：")
        print("├── 目标：通用的多线程编程")
        print("├── 方式：函数式编程（target 函数）")
        print("├── 通信：回调函数、Queue、Event 等")
        print("├── 同步：手动管理（Lock、Semaphore 等）")
        print("└── 线程安全：开发者负责")
        print()

        print("📋 QThread 设计理念：")
        print("├── 目标：GUI 应用的线程安全")
        print("├── 方式：面向对象编程（继承或 moveToThread）")
        print("├── 通信：信号槽机制（类型安全）")
        print("├── 同步：Qt 事件循环自动管理")
        print("└── 线程安全：框架自动保障")
        print()

        # 概念对比图
        print("🏗️ 架构对比：")
        print("threading 方式：")
        print("主线程 ──┬─> 工作线程1 ──┐")
        print("         ├─> 工作线程2 ──┤ 回调函数 ──> 主线程")
        print("         └─> 工作线程3 ──┘")
        print()
        print("QThread 方式：")
        print("主线程 ──┬─> QThread1 ──┐")
        print("         ├─> QThread2 ──┤ 信号 ──> 槽函数 ──> 主线程")
        print("         └─> QThread3 ──┘")

    def threading_implementation_example(self):
        """threading 实现示例"""
        print("\n🔧 threading 实现示例")
        print("-" * 40)

        class ThreadingWorker:
            """使用 threading 的工作者"""
            def __init__(self, callback=None):
                self.callback = callback
                self.thread = None
                self.result = None

            def do_work(self, task_name, duration):
                """执行工作"""
                print(f"[threading] 开始任务: {task_name}")
                time.sleep(duration)
                self.result = f"{task_name} 完成"
                print(f"[threading] 完成任务: {task_name}")

                # ⚠️ 注意：这里直接调用回调可能不安全
                if self.callback:
                    self.callback(self.result)

            def start_work(self, task_name, duration):
                """启动工作"""
                self.thread = threading.Thread(
                    target=self.do_work,
                    args=(task_name, duration),
                    name=f"ThreadingWorker-{task_name}"
                )
                self.thread.start()

            def wait_for_completion(self):
                """等待完成"""
                if self.thread:
                    self.thread.join()
                return self.result

        # 演示使用
        print("创建 threading 工作者...")

        def result_callback(result):
            # ❌ 这个回调可能在非主线程中执行，对 GUI 操作不安全
            print(f"[回调] 收到结果: {result}")

        worker = ThreadingWorker(callback=result_callback)
        worker.start_work("测试任务", 2)

        result = worker.wait_for_completion()
        print(f"主线程收到结果: {result}")

        print("\n⚠️ threading 的问题：")
        print("1. 回调函数在哪个线程中执行？不确定！")
        print("2. 如何保证 GUI 操作的线程安全？需要手动处理！")
        print("3. 如何处理复杂的线程间通信？需要自己设计！")

    def qthread_implementation_example(self):
        """QThread 实现示例"""
        print("\n🔧 QThread 实现示例")
        print("-" * 40)

        class QThreadWorker(QThread):
            """使用 QThread 的工作者"""
            # 定义信号（替代回调）
            started = pyqtSignal(str)      # 开始信号
            progress = pyqtSignal(int, str) # 进度信号
            finished = pyqtSignal(str)     # 完成信号

            def __init__(self, task_name, duration):
                super().__init__()
                self.task_name = task_name
                self.duration = duration
                self.setObjectName(f"QThreadWorker-{task_name}")

            def run(self):
                """重写 run 方法（替代 target 函数）"""
                self.started.emit(self.task_name)
                print(f"[QThread] 开始任务: {self.task_name}")

                # 模拟进度更新
                for i in range(0, 101, 25):
                    time.sleep(self.duration * 0.25)
                    self.progress.emit(i, f"处理中 {i}%")

                result = f"{self.task_name} 完成"
                print(f"[QThread] 完成任务: {self.task_name}")
                self.finished.emit(result)

        # 注意：这个示例只是展示 QThread 的用法，实际 GUI 部分需要 QApplication
        print("QThread 的优势：")
        print("1. ✅ 信号槽机制确保类型安全")
        print("2. ✅ Qt 自动处理线程安全的 GUI 更新")
        print("3. ✅ 内置事件循环，支持定时器等高级功能")
        print("4. ✅ 与 Qt 框架完美集成")

    def create_gui_demo(self):
        """创建 GUI 演示"""
        print("\n🖥️ 创建 GUI 对比演示...")
        print("-" * 40)

        # 创建 QApplication
        app = QApplication(sys.argv)

        # 创建主窗口
        window = ThreadComparisonWindow()
        window.show()

        print("GUI 演示窗口已启动！")
        print("请在窗口中进行操作对比...")

        return app.exec_()

    def demonstrate_migration_strategy(self):
        """演示迁移策略"""
        print("\n🚀 迁移策略：从 threading 到 QThread")
        print("-" * 40)

        print("📈 迁移路径：")
        print("阶段 1: threading + 安全机制")
        print("├── 继续使用 threading")
        print("├── 添加 QTimer 在主线程中更新 GUI")
        print("└── 使用 queue.Queue 进行线程间通信")
        print()

        print("阶段 2: 混合模式")
        print("├── threading 执行工作")
        print("├── 使用 PyQt 信号发送结果")
        print("└── 逐步引入 Qt 概念")
        print()

        print("阶段 3: 纯 QThread 模式")
        print("├── 完全迁移到 QThread")
        print("├── 使用信号槽机制")
        print("└── 充分利用 Qt 框架优势")
        print()

        # 具体迁移示例
        print("💻 具体迁移示例：")
        print()
        print("迁移前（threading + 回调）：")
        print("```python")
        print("class OldWorker:")
        print("    def __init__(self, callback):")
        print("        self.callback = callback")
        print("    ")
        print("    def do_work(self):")
        print("        result = process_data()")
        print("        self.callback(result)  # 可能不安全")
        print("```")
        print()

        print("迁移后（QThread + 信号槽）：")
        print("```python")
        print("class NewWorker(QThread):")
        print("    result_ready = pyqtSignal(str)")
        print("    ")
        print("    def run(self):")
        print("        result = process_data()")
        print("        self.result_ready.emit(result)  # 安全")
        print("```")

    def demonstrate_when_to_choose(self):
        """演示何时选择哪种实现"""
        print("\n🎯 何时选择哪种实现？")
        print("-" * 40)

        print("📋 选择 threading.Thread 的场景：")
        print("✅ 非 GUI 应用")
        print("✅ 简单的后台任务")
        print("✅ 不需要与界面交互")
        print("✅ 跨平台的通用需求")
        print("✅ 已经有大量的 threading 代码")
        print()

        print("📋 选择 QThread 的场景：")
        print("✅ PyQt/PySide GUI 应用")
        print("✅ 需要与界面交互")
        print("✅ 复杂的线程间通信")
        print("✅ 需要定时器或事件循环")
        print("✅ 与 Qt 框架深度集成")
        print()

        print("⚖️ 决策流程：")
        print("是否涉及 GUI？")
        print("├── 是 → 选择 QThread")
        print("└── 否 → 是否需要复杂通信？")
        print("    ├── 是 → 考虑 QThread")
        print("    └── 否 → 选择 threading.Thread")

    def run_comprehensive_demo(self):
        """运行综合演示"""
        print(f"\n🕒 演示开始时间: {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 70)

        # 运行所有演示
        self.demonstrate_relationship()
        self.demonstrate_design_philosophy()
        self.threading_implementation_example()
        self.qthread_implementation_example()
        self.demonstrate_migration_strategy()
        self.demonstrate_when_to_choose()

        print("\n" + "=" * 70)
        print("🎉 对比分析演示完成！")
        print("\n📚 核心要点总结：")
        print("1. threading 和 QThread 没有继承关系！")
        print("2. 设计理念不同：通用性 vs GUI专用")
        print("3. 通信方式不同：回调函数 vs 信号槽")
        print("4. 线程安全不同：手动管理 vs 自动保障")
        print("5. 适用场景不同：通用应用 vs GUI应用")
        print()
        print("💡 迁移建议：")
        print("- 不要一次性重写所有代码")
        print("- 可以混合使用两种方式")
        print("- 逐步向 QThread 迁移")
        print("- 重点关注线程安全问题")

        # 启动 GUI 演示
        print("\n🖥️ 启动 GUI 演示...")
        print("请在 GUI 窗口中体验两种方式的差异")
        return self.create_gui_demo()

class ThreadComparisonWindow(QWidget):
    """线程对比 GUI 演示窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("threading vs QThread 对比演示")
        self.setGeometry(100, 100, 800, 600)

        self.init_ui()
        self.setup_workers()

    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()

        # 标题
        title = QLabel("threading vs QThread 对比演示")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # 创建两个对比区域
        h_layout = QHBoxLayout()

        # Threading 区域
        threading_group = QGroupBox("threading.Thread 方式")
        threading_layout = QVBoxLayout()

        self.threading_btn = QPushButton("启动 threading 任务")
        self.threading_btn.clicked.connect(self.start_threading_task)

        self.threading_status = QLabel("状态: 等待")
        self.threading_progress = QProgressBar()

        self.threading_log = QTextEdit()
        self.threading_log.setMaximumHeight(200)
        self.threading_log.setPlaceholderText("threading 日志...")

        threading_layout.addWidget(self.threading_btn)
        threading_layout.addWidget(self.threading_status)
        threading_layout.addWidget(self.threading_progress)
        threading_layout.addWidget(self.threading_log)
        threading_group.setLayout(threading_layout)

        # QThread 区域
        qthread_group = QGroupBox("QThread 方式")
        qthread_layout = QVBoxLayout()

        self.qthread_btn = QPushButton("启动 QThread 任务")
        self.qthread_btn.clicked.connect(self.start_qthread_task)

        self.qthread_status = QLabel("状态: 等待")
        self.qthread_progress = QProgressBar()

        self.qthread_log = QTextEdit()
        self.qthread_log.setMaximumHeight(200)
        self.qthread_log.setPlaceholderText("QThread 日志...")

        qthread_layout.addWidget(self.qthread_btn)
        qthread_layout.addWidget(self.qthread_status)
        qthread_layout.addWidget(self.qthread_progress)
        qthread_layout.addWidget(self.qthread_log)
        qthread_group.setLayout(qthread_layout)

        h_layout.addWidget(threading_group)
        h_layout.addWidget(qthread_group)
        layout.addLayout(h_layout)

        # 控制按钮
        control_layout = QHBoxLayout()
        self.clear_btn = QPushButton("清空日志")
        self.clear_btn.clicked.connect(self.clear_logs)

        self.compare_btn = QPushButton("同时启动对比")
        self.compare_btn.clicked.connect(self.start_comparison)

        control_layout.addWidget(self.clear_btn)
        control_layout.addWidget(self.compare_btn)
        layout.addLayout(control_layout)

        # 说明信息
        info = QLabel("💡 提示：点击按钮启动对应的线程任务，观察两种方式的差异")
        info.setStyleSheet("color: #666; font-style: italic; margin: 10px;")
        layout.addWidget(info)

        self.setLayout(layout)

    def setup_workers(self):
        """设置工作者"""
        # threading 工作者
        self.threading_worker = None

        # QThread 工作者
        self.qthread_worker = None

    def log_message(self, text_edit, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        text_edit.append(f"[{timestamp}] {message}")

    def start_threading_task(self):
        """启动 threading 任务"""
        self.threading_btn.setEnabled(False)
        self.threading_status.setText("状态: 运行中...")
        self.threading_progress.setValue(0)
        self.threading_log.clear()

        self.log_message(self.threading_log, "启动 threading 任务")

        def worker_function():
            """工作函数"""
            def update_progress(value):
                # 使用 QTimer 在主线程中更新 GUI
                QTimer.singleShot(0, lambda: self.threading_progress.setValue(value))
                QTimer.singleShot(0, lambda: self.threading_status.setText(f"状态: 进度 {value}%"))

            def log(msg):
                QTimer.singleShot(0, lambda: self.log_message(self.threading_log, msg))

            for i in range(0, 101, 20):
                log(f"threading 执行中... {i}%")
                update_progress(i)
                time.sleep(0.5)

            log("threading 任务完成")
            update_progress(100)
            QTimer.singleShot(0, lambda: self.threading_status.setText("状态: 完成"))
            QTimer.singleShot(0, lambda: self.threading_btn.setEnabled(True))

        # 在新线程中执行
        self.threading_worker = threading.Thread(target=worker_function)
        self.threading_worker.start()

    def start_qthread_task(self):
        """启动 QThread 任务"""
        self.qthread_btn.setEnabled(False)
        self.qthread_status.setText("状态: 运行中...")
        self.qthread_progress.setValue(0)
        self.qthread_log.clear()

        class QThreadWorker(QThread):
            progress = pyqtSignal(int)
            finished = pyqtSignal()
            message = pyqtSignal(str)

            def run(self):
                for i in range(0, 101, 20):
                    self.message.emit(f"QThread 执行中... {i}%")
                    self.progress.emit(i)
                    time.sleep(0.5)

                self.message.emit("QThread 任务完成")
                self.progress.emit(100)
                self.finished.emit()

        self.qthread_worker = QThreadWorker()

        # 连接信号
        self.qthread_worker.progress.connect(self.qthread_progress.setValue)
        self.qthread_worker.message.connect(lambda msg: self.log_message(self.qthread_log, msg))
        self.qthread_worker.finished.connect(self.on_qthread_finished)

        self.qthread_worker.start()

    def on_qthread_finished(self):
        """QThread 完成处理"""
        self.qthread_status.setText("状态: 完成")
        self.qthread_btn.setEnabled(True)

    def clear_logs(self):
        """清空日志"""
        self.threading_log.clear()
        self.qthread_log.clear()
        self.threading_status.setText("状态: 等待")
        self.qthread_status.setText("状态: 等待")
        self.threading_progress.setValue(0)
        self.qthread_progress.setValue(0)

    def start_comparison(self):
        """同时启动对比"""
        self.clear_logs()
        self.log_message(self.threading_log, "=== 对比测试开始 ===")
        self.log_message(self.qthread_log, "=== 对比测试开始 ===")

        # 同时启动两个任务
        self.start_threading_task()
        time.sleep(0.1)  # 稍微错开
        self.start_qthread_task()

def main():
    """主函数"""
    print("🚀 启动 threading vs QThread 对比分析程序")
    print("这个程序将详细对比两种线程实现的差异")
    print()

    # 创建演示实例
    demo = ThreadingVsQThreadDemo()

    try:
        # 运行非 GUI 演示
        demo.run_comprehensive_demo()

    except KeyboardInterrupt:
        print("\n\n⏹️ 程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()