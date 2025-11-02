#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_02_Standard_Worker.py - 标准Worker模式完整实现

本实验演示PyQt多线程的标准Worker模式实现：
1. 标准Worker类的设计模式
2. 完整的信号槽接口设计
3. 参数传递和状态管理
4. 错误处理和异常捕获
5. 资源清理和生命周期管理

对应文档：pyqt_qthread_class.md 第四部分：典型实现模式 (line 472-741)
"""

import sys
import time
import traceback
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QSpinBox, QCheckBox)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt
from PyQt5.QtGui import QFont

class StandardWorker(QObject):
    """
    标准Worker模板 - 纯业务逻辑执行者
    职责：执行具体的业务逻辑，不涉及线程管理

    设计原则：
    1. 必须继承QObject以便使用信号槽和moveToThread
    2. 定义清晰的信号接口用于跨线程通信
    3. 使用@pyqtSlot装饰器标记槽方法
    4. 包含优雅的停止机制和错误处理
    """

    # 信号定义 - 与主线程通信的接口
    progress = pyqtSignal(int)           # 进度信号 (0-100)
    finished = pyqtSignal()              # 完成信号
    error = pyqtSignal(str)              # 错误信号
    result_ready = pyqtSignal(object)    # 结果信号
    status_message = pyqtSignal(str)     # 状态消息信号

    def __init__(self, task_params):
        """
        初始化Worker
        :param task_params: 任务参数，通过构造函数安全传递
        """
        super().__init__()

        # 参数验证
        if not isinstance(task_params, dict):
            raise ValueError("task_params必须是字典类型")

        self.params = task_params
        self._is_running = True           # 运行控制标志
        self._current_step = 0            # 当前进度
        self._start_time = None           # 开始时间

        # 从参数中提取配置
        self.total_steps = self.params.get('total_steps', 100)
        self.step_delay = self.params.get('step_delay', 0.01)
        self.task_name = self.params.get('task_name', '标准任务')
        self.enable_error_simulation = self.params.get('enable_error_simulation', False)

        self.status_message.emit(f"Worker初始化完成: {self.task_name}")

    @pyqtSlot()
    def execute(self):
        """
        主要的执行方法 - 必须用@pyqtSlot装饰
        这个方法将在工作线程中执行
        """
        self._start_time = time.time()
        self.status_message.emit(f"开始执行任务: {self.task_name}")

        try:
            # 执行具体任务
            self._perform_task()

            # 检查是否正常完成
            if self._is_running:
                elapsed_time = time.time() - self._start_time
                result = self._generate_result(elapsed_time)
                self.result_ready.emit(result)
                self.finished.emit()
                self.status_message.emit(f"任务完成，耗时: {elapsed_time:.2f}秒")

        except Exception as e:
            # 异常处理
            error_msg = f"任务执行失败: {str(e)}"
            self.error.emit(error_msg)
            self.status_message.emit(error_msg)

            # 记录详细的错误信息
            error_traceback = traceback.format_exc()
            print(f"Worker异常详情:\n{error_traceback}")

    def _perform_task(self):
        """
        具体的业务逻辑实现
        这里是真正的工作内容
        """
        for step in range(1, self.total_steps + 1):
            # 检查停止标志
            if not self._is_running:
                self.status_message.emit("任务被用户中断")
                break

            # 模拟错误（如果启用）
            if (self.enable_error_simulation and
                step == int(self.total_steps * 0.7)):  # 在70%进度时模拟错误
                raise ValueError("模拟的业务逻辑错误")

            # 执行具体的工作步骤
            self._process_step(step)

            # 更新进度
            self._current_step = step
            progress = int((step / self.total_steps) * 100)
            self.progress.emit(progress)

    def _process_step(self, step):
        """
        处理单个步骤的示例
        在实际应用中，这里可以是：
        - 文件读写操作
        - 网络请求
        - 数据计算
        - 图像处理
        """
        # 模拟耗时操作
        time.sleep(self.step_delay)

        # 这里是真正的业务逻辑
        # result = some_complex_operation(step)
        # return result

    def _generate_result(self, elapsed_time):
        """生成任务结果"""
        return {
            'task_name': self.task_name,
            'total_steps': self._current_step,
            'status': 'completed',
            'elapsed_time': elapsed_time,
            'params': self.params,
            'performance': {
                'steps_per_second': self._current_step / elapsed_time if elapsed_time > 0 else 0,
                'average_step_time': elapsed_time / self._current_step if self._current_step > 0 else 0
            }
        }

    def stop(self):
        """
        优雅停止任务
        设置停止标志，让任务自然结束
        """
        self._is_running = False
        self.status_message.emit("收到停止请求，正在优雅停止...")

class StandardWindow(QMainWindow):
    """
    线程控制器模板 - UI控制器
    职责：管理UI，控制线程生命周期
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_02: 标准Worker模式完整实现")
        self.setGeometry(100, 100, 900, 700)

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
        title_label = QLabel("标准Worker模式 - 最佳实践演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 参数配置区域
        config_group = QGroupBox("任务配置")
        config_layout = QVBoxLayout()

        # 第一行：基本参数
        row1_layout = QHBoxLayout()
        row1_layout.addWidget(QLabel("总步骤数:"))
        self.steps_spinbox = QSpinBox()
        self.steps_spinbox.setRange(10, 1000)
        self.steps_spinbox.setValue(100)
        row1_layout.addWidget(self.steps_spinbox)

        row1_layout.addWidget(QLabel("步骤延迟(秒):"))
        self.delay_spinbox = QSpinBox()
        self.delay_spinbox.setRange(1, 1000)
        self.delay_spinbox.setValue(10)  # 毫秒
        row1_layout.addWidget(self.delay_spinbox)
        row1_layout.addWidget(QLabel("ms"))

        row1_layout.addStretch()
        config_layout.addLayout(row1_layout)

        # 第二行：高级选项
        row2_layout = QHBoxLayout()
        self.error_simulation_checkbox = QCheckBox("启用错误模拟 (在70%进度时)")
        row2_layout.addWidget(self.error_simulation_checkbox)
        row2_layout.addStretch()
        config_layout.addLayout(row2_layout)

        config_group.setLayout(config_layout)
        main_layout.addWidget(config_group)

        # 控制按钮
        button_layout = QHBoxLayout()
        self.start_button = QPushButton("开始任务")
        self.stop_button = QPushButton("停止任务")
        self.reset_button = QPushButton("重置配置")

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addWidget(self.reset_button)
        main_layout.addLayout(button_layout)

        # 进度显示
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("任务进度:"))
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        self.status_label = QLabel("准备就绪")
        progress_layout.addWidget(self.status_label)
        main_layout.addLayout(progress_layout)

        # 日志显示
        log_group = QGroupBox("执行日志")
        log_layout = QVBoxLayout()
        self.log_text = QTextEdit()
        self.log_text.setFont(QFont("Courier", 9))
        self.log_text.setMaximumHeight(200)
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)

        # 结果显示
        result_group = QGroupBox("任务结果")
        result_layout = QVBoxLayout()
        self.result_text = QTextEdit()
        self.result_text.setFont(QFont("Courier", 9))
        self.result_text.setMaximumHeight(150)
        result_layout.addWidget(self.result_text)
        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group)

        central_widget.setLayout(main_layout)

        # 连接信号
        self.start_button.clicked.connect(self.start_task)
        self.stop_button.clicked.connect(self.stop_task)
        self.reset_button.clicked.connect(self.reset_config)

        # 初始状态
        self.stop_button.setEnabled(False)
        self.reset_config()

    def start_task(self):
        """
        启动任务的标准流程
        展示了完整的线程设置过程
        """
        # 防止重复启动
        if self.thread and self.thread.isRunning():
            self.status_label.setText("任务正在运行中...")
            return

        # 清理之前的日志和结果
        self.log_text.clear()
        self.result_text.clear()
        self.progress_bar.setValue(0)

        # 准备任务参数
        task_params = {
            'total_steps': self.steps_spinbox.value(),
            'step_delay': self.delay_spinbox.value() / 1000.0,  # 转换为秒
            'task_name': f'标准Worker任务_{time.strftime("%H%M%S")}',
            'enable_error_simulation': self.error_simulation_checkbox.isChecked(),
            'user_config': {
                'ui_thread_id': id(self),
                'start_time': time.time()
            }
        }

        self._add_log("开始启动标准Worker模式任务...")
        self._add_log(f"任务参数: {task_params}")

        # 步骤1：创建线程和Worker
        self.thread = QThread()
        self.worker = StandardWorker(task_params)

        # 步骤2：将Worker移动到线程
        self.worker.moveToThread(self.thread)
        self._add_log("✓ Worker已移动到QThread")

        # 步骤3：建立信号槽连接
        self._connect_signals()
        self._add_log("✓ 信号槽连接已建立")

        # 步骤4：启动线程
        self.thread.start()
        self._add_log("✓ QThread已启动，Worker开始执行")

        # 更新UI状态
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("任务执行中...")

    def _connect_signals(self):
        """
        建立信号槽连接的标准模式
        这是线程安全通信的关键
        """
        # 线程生命周期连接
        self.thread.started.connect(self.worker.execute)          # 线程启动时执行任务
        self.worker.finished.connect(self.thread.quit)           # 任务完成时退出线程
        self.worker.finished.connect(self.worker.deleteLater)    # 清理Worker对象
        self.thread.finished.connect(self.thread.deleteLater)    # 清理线程对象
        self.thread.finished.connect(self._cleanup_resources)    # 清理引用

        # 任务状态连接
        self.worker.progress.connect(self.update_progress)        # 进度更新
        self.worker.finished.connect(self.task_finished)         # 任务完成
        self.worker.error.connect(self.handle_error)             # 错误处理
        self.worker.result_ready.connect(self.handle_result)      # 结果处理
        self.worker.status_message.connect(self._add_log)        # 状态消息

    def stop_task(self):
        """停止任务"""
        if self.worker:
            self.worker.stop()
            self.status_label.setText("正在停止任务...")
            self._add_log("用户请求停止任务")

    def update_progress(self, value):
        """更新进度 - 在主线程中执行"""
        self.progress_bar.setValue(value)
        self.status_label.setText(f"任务执行中... {value}%")

    def task_finished(self):
        """任务完成处理 - 在主线程中执行"""
        self.status_label.setText("任务完成！")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self._add_log("✓ 任务执行完成")

    def handle_error(self, error_message):
        """错误处理 - 在主线程中执行"""
        self.status_label.setText(f"错误: {error_message}")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self._add_log(f"✗ 错误: {error_message}")

    def handle_result(self, result):
        """处理任务结果 - 在主线程中执行"""
        self._add_log("✓ 收到任务结果")

        # 格式化显示结果
        result_str = "任务执行结果:\n"
        result_str += "=" * 50 + "\n"

        if isinstance(result, dict):
            for key, value in result.items():
                if key == 'performance':
                    result_str += f"{key}:\n"
                    for perf_key, perf_value in value.items():
                        result_str += f"  {perf_key}: {perf_value}\n"
                else:
                    result_str += f"{key}: {value}\n"
        else:
            result_str += str(result)

        self.result_text.setText(result_str)

    def reset_config(self):
        """重置配置到默认值"""
        self.steps_spinbox.setValue(100)
        self.delay_spinbox.setValue(10)
        self.error_simulation_checkbox.setChecked(False)
        self._add_log("配置已重置为默认值")

    def _cleanup_resources(self):
        """清理资源引用"""
        self.thread = None
        self.worker = None
        self._add_log("✓ 资源清理完成")

    def _add_log(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.log_text.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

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
    window = StandardWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()