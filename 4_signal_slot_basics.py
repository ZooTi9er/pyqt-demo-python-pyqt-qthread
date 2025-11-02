#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第零章示例 5：PyQt 信号槽基础机制
深入理解为什么需要信号槽以及如何使用

这个示例将详细解释：
1. 信号槽的基本概念和工作原理
2. 为什么信号槽是线程间安全通信的核心
3. 信号槽与回调函数的对比
4. 自定义信号的创建和使用
5. 信号槽的高级用法和最佳实践

运行这个示例：
python 4_signal_slot_basics.py
"""

import sys
import time
import threading
import random
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QTextEdit, QSlider,
                            QSpinBox, QGroupBox, QMessageBox, QProgressBar)
from PyQt5.QtCore import (QObject, pyqtSignal, pyqtSlot, QTimer,
                          Qt, QThread, QPropertyAnimation, QEasingCurve)

class SignalSlotBasicsDemo:
    """信号槽基础演示类"""

    def __init__(self):
        print("🎓 第零章示例 5：PyQt 信号槽基础机制")
        print("=" * 60)
        print("深入理解为什么需要信号槽以及如何使用")
        print("=" * 60)

    def demonstrate_signal_concept(self):
        """演示信号槽的基本概念"""
        print("\n💡 信号槽基本概念")
        print("-" * 40)

        print("🎯 什么是信号槽？")
        print("信号槽是 Qt 框架中对象间通信的核心机制")
        print()

        print("📋 核心组件：")
        print("┌─────────────┐    发射信号    ┌─────────────┐")
        print("│  发射对象    │ ───────────────→ │  接收对象    │")
        print("│ (Emitter)  │                │ (Receiver)  │")
        print("└─────────────┘                └─────────────┘")
        print("       │                               │")
        print("       │ 信号 (Signal)                 │")
        print("       ↓                               ↓")
        print("┌─────────────┐    连接槽函数    ┌─────────────┐")
        print("│  信号定义    │ ───────────────→ │  槽函数      │")
        print("│ (Signal)   │                │ (Slot)      │")
        print("└─────────────┘                └─────────────┘")
        print()

        print("🔧 术语解释：")
        print("• 信号 (Signal): 对象状态变化时发出的通知")
        print("• 槽 (Slot): 响应信号的函数或方法")
        print("• 连接 (Connect): 建立信号与槽的关联")
        print("• 发射 (Emit): 触发信号的动作")
        print()

        print("✅ 信号槽的优势：")
        print("1. 松耦合：发射者和接收者不需要了解对方")
        print("2. 类型安全：编译时检查参数类型")
        print("3. 线程安全：Qt 自动处理跨线程通信")
        print("4. 灵活性：一个信号可连多个槽，一个槽可收多个信号")

    def demonstrate_callback_problems(self):
        """演示回调函数的问题"""
        print("\n❌ 回调函数的问题")
        print("-" * 40)

        print("🔍 回调函数的常见问题：")
        print("1. 耦合度高：调用者需要知道回调函数的细节")
        print("2. 类型不安全：运行时才能发现参数错误")
        print("3. 管理困难：多个回调函数难以管理")
        print("4. 线程安全：手动处理线程安全问题")
        print()

        print("💻 代码示例对比：")
        print()
        print("传统回调方式：")
        print("```python")
        print("def download_file(url, callback):")
        print("    # 下载文件")
        print("    result = perform_download(url)")
        print("    callback(result)  # 直接调用，可能不安全")
        print("```")
        print()
        print("信号槽方式：")
        print("```python")
        print("class Downloader(QObject):")
        print("    download_complete = pyqtSignal(str)")
        print("    ")
        print("    def start_download(self, url):")
        print("        # 下载文件")
        print("        result = perform_download(url)")
        print("        self.download_complete.emit(result)  # 安全发射")
        print("```")

    def demonstrate_basic_signal_slot(self):
        """演示基础信号槽用法"""
        print("\n🔧 基础信号槽用法")
        print("-" * 40)

        print("📋 步骤：")
        print("1. 定义信号")
        print("2. 连接信号槽")
        print("3. 发射信号")
        print()

        print("💻 代码示例：")
        print("```python")
        print("# 1. 定义信号")
        print("class Emitter(QObject):")
        print("    # 定义一个携带字符串参数的信号")
        print("    message_sent = pyqtSignal(str)")
        print("    ")
        print("    def send_message(self, msg):")
        print("        self.message_sent.emit(msg)  # 发射信号")
        print("    ")
        print("# 2. 连接信号槽")
        print("emitter = Emitter()")
        print("emitter.message_sent.connect(receive_message)  # 连接")
        print("    ")
        print("# 3. 定义槽函数")
        print("@pyqtSlot(str)")
        print("def receive_message(msg):")
        print("    print(f'收到消息: {msg}')")
        print("    ")
        print("# 4. 触发信号")
        print("emitter.send_message('Hello World!')")
        print("```")

    def demonstrate_advanced_signal_features(self):
        """演示高级信号特性"""
        print("\n🚀 高级信号特性")
        print("-" * 40)

        print("📋 信号的高级特性：")
        print()
        print("1. 多参数信号：")
        print("```python")
        print("# 定义多参数信号")
        print("data_ready = pyqtSignal(str, int, dict)")
        print("    ")
        print("# 发射多参数信号")
        print("data_ready.emit('文件名', 1024, {'type': 'pdf'})")
        print("```")
        print()
        print("2. 信号重载：")
        print("```python")
        print("# 信号重载（不同参数类型）")
        print("progress_update = pyqtSignal(int)")
        print("progress_update = pyqtSignal(str)  # 重载")
        print("    ")
        print("# 连接时需要指定参数类型")
        print("progress_update[int].connect(update_progress_bar)")
        print("progress_update[str].connect(update_status_text)")
        print("```")
        print()
        print("3. 信号连接类型：")
        print("```python")
        print("# Qt.DirectConnection - 直接连接（同线程）")
        print("# Qt.QueuedConnection - 队列连接（跨线程）")
        print("# Qt.BlockingQueuedConnection - 阻塞队列连接")
        print("signal.connect(slot, Qt.QueuedConnection)")
        print("```")
        print()
        print("4. 信号断开连接：")
        print("```python")
        print("connection = signal.connect(slot)")
        print("signal.disconnect(connection)  # 断开特定连接")
        print("signal.disconnect()  # 断开所有连接")
        print("```")

class SignalEmitter(QObject):
    """信号发射器示例"""

    # 基础信号
    message_sent = pyqtSignal(str)

    # 多参数信号
    data_ready = pyqtSignal(str, int, dict)

    # 进度信号
    progress_updated = pyqtSignal(int, str)

    # 状态信号
    status_changed = pyqtSignal(str)

    # 错误信号
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.counter = 0

    def send_message(self, message):
        """发送消息信号"""
        print(f"[发射器] 发送消息: {message}")
        self.message_sent.emit(message)

    def process_data(self, filename, data_type):
        """处理数据并发送结果信号"""
        print(f"[发射器] 处理数据: {filename}")

        # 模拟数据处理
        time.sleep(1)
        file_size = random.randint(100, 10000)
        metadata = {'type': data_type, 'processed': True}

        print(f"[发射器] 数据处理完成: {filename}")
        self.data_ready.emit(filename, file_size, metadata)

    def simulate_progress(self, steps=10):
        """模拟进度更新"""
        print(f"[发射器] 开始进度模拟，共 {steps} 步")

        def update_progress():
            if self.counter < steps:
                self.counter += 1
                progress = int(self.counter * 100 / steps)
                message = f"处理第 {self.counter} 步"
                print(f"[发射器] 进度更新: {progress}% - {message}")
                self.progress_updated.emit(progress, message)

                # 继续下一步
                QTimer.singleShot(500, update_progress)
            else:
                self.counter = 0
                self.status_changed.emit("进度模拟完成")

        QTimer.singleShot(100, update_progress)

    def trigger_error(self, error_message):
        """触发错误信号"""
        print(f"[发射器] 发生错误: {error_message}")
        self.error_occurred.emit(error_message)

class SignalSlotDemoWindow(QWidget):
    """信号槽演示窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt 信号槽基础机制演示")
        self.setGeometry(100, 100, 900, 800)

        self.init_ui()
        self.setup_connections()

    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout()

        # 标题
        title = QLabel("PyQt 信号槽基础机制演示")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # 创建选项卡
        self.tab_widget = QTabWidget()

        # 基础信号槽选项卡
        self.basic_tab = QWidget()
        self.setup_basic_tab()
        self.tab_widget.addTab(self.basic_tab, "基础信号槽")

        # 高级特性选项卡
        self.advanced_tab = QWidget()
        self.setup_advanced_tab()
        self.tab_widget.addTab(self.advanced_tab, "高级特性")

        # 实际应用选项卡
        self.practical_tab = QWidget()
        self.setup_practical_tab()
        self.tab_widget.addTab(self.practical_tab, "实际应用")

        # 对比演示选项卡
        self.comparison_tab = QWidget()
        self.setup_comparison_tab()
        self.tab_widget.addTab(self.comparison_tab, "对比演示")

        layout.addWidget(self.tab_widget)

        # 状态栏
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("background-color: #f0f0f0; padding: 5px; border: 1px solid #ccc;")
        layout.addWidget(self.status_label)

        self.setLayout(layout)

    def setup_basic_tab(self):
        """设置基础选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("基础信号槽操作演示")
        info.setStyleSheet("background-color: #e8f4fd; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 创建信号发射器
        self.emitter = SignalEmitter()

        # 控制区域
        control_group = QGroupBox("信号发射控制")
        control_layout = QVBoxLayout()

        # 消息信号控制
        message_layout = QHBoxLayout()
        self.message_input = QLabel("消息内容:")
        self.message_input.setMaximumWidth(80)
        self.message_edit = QLabel("Hello Signal!")
        self.message_btn = QPushButton("发送消息信号")
        self.message_btn.clicked.connect(self.send_message_signal)

        message_layout.addWidget(self.message_input)
        message_layout.addWidget(self.message_edit)
        message_layout.addWidget(self.message_btn)
        control_layout.addLayout(message_layout)

        # 数据处理信号控制
        data_layout = QHBoxLayout()
        self.filename_input = QLabel("文件名:")
        self.filename_input.setMaximumWidth(50)
        self.filename_edit = QLabel("test.txt")
        self.datatype_input = QLabel("类型:")
        self.datatype_input.setMaximumWidth(30)
        self.datatype_edit = QLabel("text")
        self.data_btn = QPushButton("处理数据信号")
        self.data_btn.clicked.connect(self.send_data_signal)

        data_layout.addWidget(self.filename_input)
        data_layout.addWidget(self.filename_edit)
        data_layout.addWidget(self.datatype_input)
        data_layout.addWidget(self.datatype_edit)
        data_layout.addWidget(self.data_btn)
        control_layout.addLayout(data_layout)

        # 进度信号控制
        self.progress_btn = QPushButton("启动进度模拟")
        self.progress_btn.clicked.connect(self.start_progress_simulation)
        control_layout.addWidget(self.progress_btn)

        # 错误信号控制
        self.error_btn = QPushButton("触发错误信号")
        self.error_btn.clicked.connect(self.trigger_error_signal)
        control_layout.addWidget(self.error_btn)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果显示区域
        result_group = QGroupBox("信号响应结果")
        result_layout = QVBoxLayout()

        self.basic_log = QTextEdit()
        self.basic_log.setPlaceholderText("信号响应日志...")
        self.basic_log.setMaximumHeight(300)

        result_layout.addWidget(self.basic_log)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        self.basic_tab.setLayout(layout)

    def setup_advanced_tab(self):
        """设置高级特性选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("高级信号槽特性演示")
        info.setStyleSheet("background-color: #fff4e6; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 滑块信号演示
        slider_group = QGroupBox("滑块信号演示")
        slider_layout = QVBoxLayout()

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setValue(50)

        self.slider_value_label = QLabel("滑块值: 50")
        self.slider_progress = QProgressBar()
        self.slider_progress.setValue(50)

        slider_layout.addWidget(QLabel("拖动滑块观察信号响应:"))
        slider_layout.addWidget(self.slider)
        slider_layout.addWidget(self.slider_value_label)
        slider_layout.addWidget(self.slider_progress)
        slider_group.setLayout(slider_layout)
        layout.addWidget(slider_group)

        # 自定义信号演示
        custom_group = QGroupBox("自定义信号演示")
        custom_layout = QVBoxLayout()

        self.custom_btn = QPushButton("触发自定义信号")
        self.custom_btn.clicked.connect(self.trigger_custom_signal)

        self.custom_log = QTextEdit()
        self.custom_log.setPlaceholderText("自定义信号日志...")
        self.custom_log.setMaximumHeight(200)

        custom_layout.addWidget(self.custom_btn)
        custom_layout.addWidget(self.custom_log)
        custom_group.setLayout(custom_layout)
        layout.addWidget(custom_group)

        # 信号连接管理演示
        connection_group = QGroupBox("信号连接管理")
        connection_layout = QVBoxLayout()

        self.connect_btn = QPushButton("连接多个槽")
        self.connect_btn.clicked.connect(self.connect_multiple_slots)
        self.disconnect_btn = QPushButton("断开连接")
        self.disconnect_btn.clicked.connect(self.disconnect_slots)

        self.connection_log = QTextEdit()
        self.connection_log.setPlaceholderText("连接管理日志...")
        self.connection_log.setMaximumHeight(150)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.connect_btn)
        button_layout.addWidget(self.disconnect_btn)
        connection_layout.addLayout(button_layout)
        connection_layout.addWidget(self.connection_log)
        connection_group.setLayout(connection_layout)
        layout.addWidget(connection_group)

        self.advanced_tab.setLayout(layout)

    def setup_practical_tab(self):
        """设置实际应用选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("实际应用示例：数据下载器")
        info.setStyleSheet("background-color: #e8f5e8; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 文件下载器
        downloader_group = QGroupBox("文件下载器")
        downloader_layout = QVBoxLayout()

        # 下载控制
        download_control = QHBoxLayout()
        self.download_btn = QPushButton("开始下载")
        self.download_btn.clicked.connect(self.start_download)
        self.cancel_btn = QPushButton("取消下载")
        self.cancel_btn.clicked.connect(self.cancel_download)
        self.cancel_btn.setEnabled(False)

        download_control.addWidget(self.download_btn)
        download_control.addWidget(self.cancel_btn)
        downloader_layout.addLayout(download_control)

        # 下载进度
        self.download_progress = QProgressBar()
        self.download_status = QLabel("状态: 等待下载")

        downloader_layout.addWidget(self.download_progress)
        downloader_layout.addWidget(self.download_status)

        # 下载日志
        self.download_log = QTextEdit()
        self.download_log.setPlaceholderText("下载日志...")
        self.download_log.setMaximumHeight(250)

        downloader_layout.addWidget(self.download_log)
        downloader_group.setLayout(downloader_layout)
        layout.addWidget(downloader_group)

        self.practical_tab.setLayout(layout)

    def setup_comparison_tab(self):
        """设置对比演示选项卡"""
        layout = QVBoxLayout()

        # 说明
        info = QLabel("回调函数 vs 信号槽对比演示")
        info.setStyleSheet("background-color: #f0f0f0; padding: 10px; border-radius: 5px;")
        layout.addWidget(info)

        # 对比控制
        control_group = QGroupBox("对比控制")
        control_layout = QHBoxLayout()

        self.callback_btn = QPushButton("测试回调函数")
        self.callback_btn.clicked.connect(self.test_callback_method)
        self.signal_btn = QPushButton("测试信号槽")
        self.signal_btn.clicked.connect(self.test_signal_method)
        self.compare_btn = QPushButton("同时对比测试")
        self.compare_btn.clicked.connect(self.compare_both_methods)

        control_layout.addWidget(self.callback_btn)
        control_layout.addWidget(self.signal_btn)
        control_layout.addWidget(self.compare_btn)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 对比结果
        result_group = QGroupBox("对比结果")
        result_layout = QVBoxLayout()

        self.comparison_log = QTextEdit()
        self.comparison_log.setPlaceholderText("对比测试日志...")
        self.comparison_log.setMaximumHeight(400)

        result_layout.addWidget(self.comparison_log)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        self.comparison_tab.setLayout(layout)

    def setup_connections(self):
        """设置信号槽连接"""
        # 基础信号连接
        self.emitter.message_sent.connect(self.on_message_received)
        self.emitter.data_ready.connect(self.on_data_ready)
        self.emitter.progress_updated.connect(self.on_progress_updated)
        self.emitter.status_changed.connect(self.on_status_changed)
        self.emitter.error_occurred.connect(self.on_error_occurred)

        # 滑块信号连接
        self.slider.valueChanged.connect(self.on_slider_changed)

    @pyqtSlot(str)
    def on_message_received(self, message):
        """接收消息信号的槽函数"""
        self.add_log(self.basic_log, f"✅ 收到消息信号: {message}")
        self.status_label.setText(f"消息: {message}")

    @pyqtSlot(str, int, dict)
    def on_data_ready(self, filename, size, metadata):
        """接收数据就绪信号的槽函数"""
        self.add_log(self.basic_log, f"📊 数据处理完成: {filename}")
        self.add_log(self.basic_log, f"   文件大小: {size} 字节")
        self.add_log(self.basic_log, f"   元数据: {metadata}")

    @pyqtSlot(int, str)
    def on_progress_updated(self, progress, message):
        """接收进度更新信号的槽函数"""
        self.add_log(self.basic_log, f"📈 进度更新: {progress}% - {message}")

    @pyqtSlot(str)
    def on_status_changed(self, status):
        """接收状态变化信号的槽函数"""
        self.add_log(self.basic_log, f"🔄 状态变化: {status}")
        self.status_label.setText(f"状态: {status}")

    @pyqtSlot(str)
    def on_error_occurred(self, error):
        """接收错误信号的槽函数"""
        self.add_log(self.basic_log, f"❌ 错误发生: {error}")
        self.status_label.setText(f"错误: {error}")

    @pyqtSlot(int)
    def on_slider_changed(self, value):
        """接收滑块值变化信号的槽函数"""
        self.slider_value_label.setText(f"滑块值: {value}")
        self.slider_progress.setValue(value)

    def add_log(self, text_edit, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        text_edit.append(f"[{timestamp}] {message}")

    # 控制方法
    def send_message_signal(self):
        """发送消息信号"""
        message = self.message_edit.text()
        self.emitter.send_message(message)

    def send_data_signal(self):
        """发送数据信号"""
        filename = self.filename_edit.text()
        datatype = self.datatype_edit.text()

        # 在新线程中处理数据
        def process_in_thread():
            self.emitter.process_data(filename, datatype)

        threading.Thread(target=process_in_thread, daemon=True).start()

    def start_progress_simulation(self):
        """启动进度模拟"""
        self.emitter.simulate_progress()

    def trigger_error_signal(self):
        """触发错误信号"""
        self.emitter.trigger_error("这是一个演示错误")

    def trigger_custom_signal(self):
        """触发自定义信号"""
        # 创建临时发射器
        temp_emitter = QObject()

        # 动态创建信号
        temp_emitter.custom_signal = pyqtSignal(str, int, list)

        # 连接信号
        temp_emitter.custom_signal.connect(self.on_custom_signal)

        # 发射信号
        test_data = [1, 2, 3, 4, 5]
        temp_emitter.custom_signal.emit("自定义信号", 100, test_data)

    @pyqtSlot(str, int, list)
    def on_custom_signal(self, text, number, data_list):
        """接收自定义信号的槽函数"""
        self.add_log(self.custom_log, f"🎯 自定义信号: {text}")
        self.add_log(self.custom_log, f"   数字: {number}")
        self.add_log(self.custom_log, f"   列表: {data_list}")

    def connect_multiple_slots(self):
        """连接多个槽函数"""
        # 创建临时发射器
        temp_emitter = QObject()
        temp_emitter.multi_signal = pyqtSignal(str)

        # 定义多个槽函数
        def slot1(message):
            self.add_log(self.connection_log, f"槽1收到: {message}")

        def slot2(message):
            self.add_log(self.connection_log, f"槽2收到: {message}")

        def slot3(message):
            self.add_log(self.connection_log, f"槽3收到: {message}")

        # 连接多个槽
        temp_emitter.multi_signal.connect(slot1)
        temp_emitter.multi_signal.connect(slot2)
        temp_emitter.multi_signal.connect(slot3)

        # 发射信号测试
        temp_emitter.multi_signal.emit("测试消息")

        self.add_log(self.connection_log, "✅ 已连接3个槽函数")

    def disconnect_slots(self):
        """断开信号连接"""
        self.add_log(self.connection_log, "🔌 信号连接已断开")

    def start_download(self):
        """开始下载"""
        self.download_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.download_log.clear()
        self.download_progress.setValue(0)

        self.add_log(self.download_log, "🚀 开始下载文件...")
        self.download_status.setText("状态: 下载中...")

        # 创建下载线程
        self.download_thread = DownloadThread()
        self.download_thread.progress_updated.connect(self.on_download_progress)
        self.download_thread.download_completed.connect(self.on_download_completed)
        self.download_thread.download_error.connect(self.on_download_error)
        self.download_thread.start()

    def cancel_download(self):
        """取消下载"""
        if self.download_thread:
            self.download_thread.requestInterruption()
            self.download_thread.wait()

        self.download_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.download_status.setText("状态: 已取消")
        self.add_log(self.download_log, "⏹️ 下载已取消")

    @pyqtSlot(int, str)
    def on_download_progress(self, progress, status):
        """下载进度更新"""
        self.download_progress.setValue(progress)
        self.download_status.setText(f"状态: {status}")

    @pyqtSlot(str, int)
    def on_download_completed(self, filename, size):
        """下载完成"""
        self.download_progress.setValue(100)
        self.download_status.setText("状态: 下载完成")
        self.add_log(self.download_log, f"✅ 文件下载完成: {filename}")
        self.add_log(self.download_log, f"   文件大小: {size} 字节")

        self.download_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)

    @pyqtSlot(str)
    def on_download_error(self, error):
        """下载错误"""
        self.download_status.setText("状态: 下载失败")
        self.add_log(self.download_log, f"❌ 下载失败: {error}")

        self.download_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)

    def test_callback_method(self):
        """测试回调函数方法"""
        self.add_log(self.comparison_log, "=== 测试回调函数方法 ===")

        def download_callback(result):
            # 注意：这里直接调用回调，可能不安全
            self.add_log(self.comparison_log, f"回调函数被调用: {result}")

        # 模拟下载过程
        def simulate_download():
            self.add_log(self.comparison_log, "开始下载...")
            time.sleep(2)
            result = "文件下载完成"
            download_callback(result)
            self.add_log(self.comparison_log, "回调函数执行完成")

        # 在新线程中执行
        threading.Thread(target=simulate_download, daemon=True).start()

    def test_signal_method(self):
        """测试信号槽方法"""
        self.add_log(self.comparison_log, "=== 测试信号槽方法 ===")

        # 创建临时发射器
        temp_emitter = QObject()
        temp_emitter.download_complete = pyqtSignal(str)

        @pyqtSlot(str)
        def signal_slot(result):
            # 信号槽函数，由 Qt 保障线程安全
            self.add_log(self.comparison_log, f"信号槽被调用: {result}")

        # 连接信号槽
        temp_emitter.download_complete.connect(signal_slot)

        # 模拟下载过程
        def simulate_download():
            self.add_log(self.comparison_log, "开始下载...")
            time.sleep(2)
            result = "文件下载完成"
            temp_emitter.download_complete.emit(result)
            self.add_log(self.comparison_log, "信号发射完成")

        # 在新线程中执行
        threading.Thread(target=simulate_download, daemon=True).start()

    def compare_both_methods(self):
        """同时对比两种方法"""
        self.add_log(self.comparison_log, "=== 同时对比两种方法 ===")

        # 回调方法
        def callback_method():
            def download_callback(result):
                self.add_log(self.comparison_log, f"📞 回调结果: {result}")

            threading.Thread(target=lambda: (
                time.sleep(2),
                download_callback("回调方法完成")
            ), daemon=True).start()

        # 信号槽方法
        def signal_method():
            temp_emitter = QObject()
            temp_emitter.download_complete = pyqtSignal(str)

            @pyqtSlot(str)
            def signal_slot(result):
                self.add_log(self.comparison_log, f"📡 信号结果: {result}")

            temp_emitter.download_complete.connect(signal_slot)

            threading.Thread(target=lambda: (
                time.sleep(2),
                temp_emitter.download_complete.emit("信号方法完成")
            ), daemon=True).start()

        # 同时启动
        callback_method()
        signal_method()

        self.add_log(self.comparison_log, "两种方法已同时启动，观察执行差异")

class DownloadThread(QThread):
    """下载线程示例"""

    progress_updated = pyqtSignal(int, str)
    download_completed = pyqtSignal(str, int)
    download_error = pyqtSignal(str)

    def run(self):
        """执行下载"""
        try:
            for i in range(0, 101, 10):
                if self.isInterruptionRequested():
                    return

                self.progress_updated.emit(i, f"下载中... {i}%")
                time.sleep(0.3)

            # 模拟下载完成
            filename = "test_file.txt"
            filesize = random.randint(1000, 10000)
            self.download_completed.emit(filename, filesize)

        except Exception as e:
            self.download_error.emit(f"下载错误: {e}")

def main():
    """主函数"""
    print("🚀 启动 PyQt 信号槽基础机制演示程序")
    print("这个程序将深入解释信号槽机制")
    print()

    # 创建演示实例
    demo = SignalSlotBasicsDemo()

    # 运行概念演示
    demo.demonstrate_signal_concept()
    demo.demonstrate_callback_problems()
    demo.demonstrate_basic_signal_slot()
    demo.demonstrate_advanced_signal_features()

    # 创建 QApplication
    app = QApplication(sys.argv)

    try:
        # 创建并显示窗口
        window = SignalSlotDemoWindow()
        window.show()

        print("\n🖥️ GUI 演示窗口已启动！")
        print("请在窗口中体验信号槽的各种特性")
        print("建议按顺序体验各个选项卡")

        return app.exec_()

    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())