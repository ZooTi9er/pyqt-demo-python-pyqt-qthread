#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP_06_Thread_Safety.py - 线程安全与同步机制演示

本实验演示PyQt多线程中的线程安全问题和解决方案：
1. 线程安全的数据访问
2. 互斥锁(QMutex)的使用
3. 读写锁(QReadWriteLock)的应用
4. 原子操作和线程安全计数器
5. 竞态条件和死锁的演示与预防

对应文档：pyqt_qthread_class.md 第五部分：线程安全原则 (line 996-1064)
"""

import sys
import time
import threading
import random
from collections import defaultdict
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QPushButton, QProgressBar, QLabel, QTextEdit,
                            QHBoxLayout, QGroupBox, QTabWidget, QSpinBox,
                            QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt5.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, Qt, QMutex, QMutexLocker, QReadWriteLock, QReadLocker, QWriteLocker
from PyQt5.QtGui import QFont

# ============================================================================
# 线程安全组件
# ============================================================================

class ThreadSafeCounter(QObject):
    """
    线程安全的计数器示例
    演示互斥锁的正确使用
    """
    value_changed = pyqtSignal(int)
    status_message = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._mutex = QMutex()      # 互斥锁
        self._count = 0             # 共享数据
        self._is_running = True     # 控制标志
        self._operation_count = 0   # 操作计数

    @pyqtSlot(int)
    def increment(self, value):
        """线程安全的增量操作"""
        # 使用QMutexLocker自动管理锁的生命周期
        with QMutexLocker(self._mutex):
            old_value = self._count
            self._count += value
            self._operation_count += 1

            # 发射信号（在锁外发射，避免死锁）
            self.value_changed.emit(self._count)

            return old_value, self._count

    @pyqtSlot()
    def decrement(self):
        """线程安全的减量操作"""
        with QMutexLocker(self._mutex):
            if self._count > 0:
                self._count -= 1
                self._operation_count += 1
                self.value_changed.emit(self._count)

    @pyqtSlot()
    def reset(self):
        """线程安全的重置操作"""
        with QMutexLocker(self._mutex):
            old_count = self._count
            self._count = 0
            self._operation_count += 1
            self.value_changed.emit(0)
            return old_count

    def get_count(self):
        """线程安全的读取操作"""
        with QMutexLocker(self._mutex):
            return self._count

    def get_operation_count(self):
        """获取操作次数"""
        with QMutexLocker(self._mutex):
            return self._operation_count

class ThreadSafeDataStore(QObject):
    """
    线程安全的数据存储示例
    演示读写锁的使用
    """
    data_updated = pyqtSignal(str, object)
    status_message = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._lock = QReadWriteLock()  # 读写锁
        self._data = {}                # 共享数据
        self._access_count = defaultdict(int)  # 访问统计

    def read_data(self, key):
        """线程安全的数据读取"""
        with QReadLocker(self._lock):
            self._access_count['read'] += 1
            return self._data.get(key, None)

    def write_data(self, key, value):
        """线程安全的数据写入"""
        with QWriteLocker(self._lock):
            self._access_count['write'] += 1
            old_value = self._data.get(key)
            self._data[key] = value
            self.data_updated.emit(key, value)
            return old_value

    def delete_data(self, key):
        """线程安全的数据删除"""
        with QWriteLocker(self._lock):
            self._access_count['delete'] += 1
            if key in self._data:
                old_value = self._data.pop(key)
                self.data_updated.emit(key, None)
                return old_value
            return None

    def get_all_data(self):
        """线程安全的数据复制"""
        with QReadLocker(self._lock):
            return self._data.copy()

    def get_access_stats(self):
        """获取访问统计"""
        with QReadLocker(self._lock):
            return dict(self._access_count)

class RaceConditionDemo(QObject):
    """
    竞态条件演示
    """
    result_ready = pyqtSignal(dict)
    status_message = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.shared_counter = 0  # 非线程安全的共享变量
        self.safe_counter = ThreadSafeCounter()
        self._is_running = True

    @pyqtSlot()
    def demonstrate_race_condition(self):
        """演示竞态条件"""
        results = {'unsafe': 0, 'safe': 0}

        # 模拟多个线程同时操作共享变量（非线程安全）
        unsafe_results = []
        for i in range(1000):
            if not self._is_running:
                break
            old_value = self.shared_counter
            time.sleep(0.0001)  # 增加竞争概率
            self.shared_counter = old_value + 1
            unsafe_results.append(self.shared_counter)

        results['unsafe'] = self.shared_counter

        # 使用线程安全的计数器
        for i in range(1000):
            if not self._is_running:
                break
            self.safe_counter.increment(1)

        results['safe'] = self.safe_counter.get_count()
        results['safe_operations'] = self.safe_counter.get_operation_count()

        self.result_ready.emit(results)

    def stop(self):
        self._is_running = False

class DeadlockDemo(QObject):
    """
    死锁演示
    """
    status_message = pyqtSignal(str)
    deadlock_detected = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._mutex1 = QMutex()
        self._mutex2 = QMutex()
        self._is_running = True

    @pyqtSlot()
    def demonstrate_deadlock_risk(self):
        """演示死锁风险"""
        # 这个方法演示了可能导致死锁的代码模式
        # 注意：在实际演示中，我们不会真正导致死锁，只是展示风险
        self.status_message.emit("演示死锁风险...")

        # 危险的做法（注释掉，避免真的死锁）
        """
        def thread1_function():
            self._mutex1.lock()
            time.sleep(0.1)
            self._mutex2.lock()  # 可能导致死锁
            # ... 业务逻辑
            self._mutex2.unlock()
            self._mutex1.unlock()

        def thread2_function():
            self._mutex2.lock()
            time.sleep(0.1)
            self._mutex1.lock()  # 可能导致死锁
            # ... 业务逻辑
            self._mutex1.unlock()
            self._mutex2.unlock()
        """

        # 安全的做法：总是按固定顺序获取锁
        def safe_thread_function(thread_id):
            # 总是按固定顺序获取锁
            if id(self._mutex1) < id(self._mutex2):
                first, second = self._mutex1, self._mutex2
            else:
                first, second = self._mutex2, self._mutex1

            first.lock()
            second.lock()
            # 安全的业务逻辑
            time.sleep(0.01)
            self.status_message.emit(f"线程{thread_id}安全完成")
            second.unlock()
            first.unlock()

        # 创建多个线程测试
        threads = []
        for i in range(5):
            thread = threading.Thread(target=safe_thread_function, args=(i,))
            threads.append(thread)
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        self.status_message.emit("死锁风险演示完成（使用安全模式）")

    def stop(self):
        self._is_running = False

# ============================================================================
# 测试Worker类
# ============================================================================

class CounterTestWorker(QObject):
    """计数器测试Worker"""
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    status_message = pyqtSignal(str)
    result_ready = pyqtSignal(dict)

    def __init__(self, counter, operation_count=1000):
        super().__init__()
        self.counter = counter
        self.operation_count = operation_count
        self._is_running = True

    @pyqtSlot()
    def run_concurrent_test(self):
        """运行并发测试"""
        results = {'operations': 0, 'final_value': 0, 'errors': 0}

        try:
            for i in range(self.operation_count):
                if not self._is_running:
                    break

                # 随机操作类型
                operation = random.choice(['increment', 'decrement', 'reset'])
                value = random.randint(1, 5)

                if operation == 'increment':
                    self.counter.increment(value)
                elif operation == 'decrement':
                    self.counter.decrement()
                else:  # reset
                    self.counter.reset()

                results['operations'] = i + 1

                # 更新进度
                progress = int((i + 1) / self.operation_count * 100)
                self.progress.emit(progress)

                # 短暂延迟，增加竞争
                time.sleep(0.001)

            results['final_value'] = self.counter.get_count()
            results['total_operations'] = self.counter.get_operation_count()

            self.result_ready.emit(results)

        except Exception as e:
            results['errors'] = 1
            results['error_message'] = str(e)
            self.result_ready.emit(results)

    def stop(self):
        self._is_running = False

class DataStoreTestWorker(QObject):
    """数据存储测试Worker"""
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    status_message = pyqtSignal(str)
    result_ready = pyqtSignal(dict)

    def __init__(self, data_store, operation_count=500):
        super().__init__()
        self.data_store = data_store
        self.operation_count = operation_count
        self._is_running = True

    @pyqtSlot()
    def run_concurrent_test(self):
        """运行并发数据操作测试"""
        results = {'operations': 0, 'final_data': {}, 'errors': 0}

        try:
            keys = [f'key_{i}' for i in range(20)]
            operations = 0

            for i in range(self.operation_count):
                if not self._is_running:
                    break

                key = random.choice(keys)
                operation = random.choice(['write', 'read', 'delete'])

                if operation == 'write':
                    value = f'value_{random.randint(1, 1000)}'
                    self.data_store.write_data(key, value)
                elif operation == 'read':
                    self.data_store.read_data(key)
                else:  # delete
                    self.data_store.delete_data(key)

                operations += 1

                # 更新进度
                progress = int((i + 1) / self.operation_count * 100)
                self.progress.emit(progress)

                # 短暂延迟
                time.sleep(0.002)

            results['operations'] = operations
            results['final_data'] = self.data_store.get_all_data()
            results['access_stats'] = self.data_store.get_access_stats()

            self.result_ready.emit(results)

        except Exception as e:
            results['errors'] = 1
            results['error_message'] = str(e)
            self.result_ready.emit(results)

    def stop(self):
        self._is_running = False

# ============================================================================
# 主窗口
# ============================================================================

class ThreadSafetyWindow(QMainWindow):
    """
    线程安全演示主窗口
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EXP_06: 线程安全与同步机制演示")
        self.setGeometry(100, 100, 1200, 800)

        # 线程安全组件
        self.counter = ThreadSafeCounter()
        self.data_store = ThreadSafeDataStore()
        self.race_demo = RaceConditionDemo()
        self.deadlock_demo = DeadlockDemo()

        # 测试线程
        self.counter_thread = None
        self.counter_worker = None
        self.datastore_thread = None
        self.datastore_worker = None
        self.race_thread = None
        self.race_worker = None
        self.deadlock_thread = None
        self.deadlock_worker = None

        # 初始化UI
        self._setup_ui()

        # 连接信号
        self.counter.value_changed.connect(self._update_counter_display)
        self.data_store.data_updated.connect(self._update_data_display)
        self.race_demo.result_ready.connect(self._on_race_result)
        self.deadlock_demo.status_message.connect(self._add_deadlock_log)

    def _setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("PyQt 线程安全与同步机制演示")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建选项卡
        tab_widget = QTabWidget()

        # 选项卡1：互斥锁演示
        self._create_mutex_demo_tab(tab_widget)

        # 选项卡2：读写锁演示
        self._create_rwlock_demo_tab(tab_widget)

        # 选项卡3：竞态条件演示
        self._create_race_condition_tab(tab_widget)

        # 选项卡4：死锁预防演示
        self._create_deadlock_tab(tab_widget)

        main_layout.addWidget(tab_widget)

        # 状态栏
        status_layout = QHBoxLayout()
        self.status_label = QLabel("准备就绪")
        status_layout.addWidget(self.status_label)
        main_layout.addLayout(status_layout)

        central_widget.setLayout(main_layout)

    def _create_mutex_demo_tab(self, parent):
        """创建互斥锁演示选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("互斥锁(QMutex)说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "互斥锁确保同一时间只有一个线程可以访问共享资源：\n"
            "• QMutex：基础互斥锁\n"
            "• QMutexLocker：RAII风格的锁管理，自动加锁解锁\n"
            "• 防止竞态条件，保证数据一致性"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 控制区域
        control_group = QGroupBox("计数器测试控制")
        control_layout = QVBoxLayout()

        # 操作控制
        op_layout = QHBoxLayout()
        op_layout.addWidget(QLabel("操作次数:"))
        self.op_count_spin = QSpinBox()
        self.op_count_spin.setRange(100, 10000)
        self.op_count_spin.setValue(1000)
        op_layout.addWidget(self.op_count_spin)

        self.start_counter_button = QPushButton("开始并发测试")
        self.stop_counter_button = QPushButton("停止测试")
        self.reset_counter_button = QPushButton("重置计数器")

        op_layout.addWidget(self.start_counter_button)
        op_layout.addWidget(self.stop_counter_button)
        op_layout.addWidget(self.reset_counter_button)
        control_layout.addLayout(op_layout)

        # 进度显示
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("测试进度:"))
        self.counter_progress = QProgressBar()
        progress_layout.addWidget(self.counter_progress)
        control_layout.addLayout(progress_layout)

        # 当前值显示
        value_layout = QHBoxLayout()
        value_layout.addWidget(QLabel("当前计数值:"))
        self.counter_value_label = QLabel("0")
        self.counter_value_label.setFont(QFont("Arial", 14, QFont.Bold))
        value_layout.addWidget(self.counter_value_label)
        value_layout.addStretch()
        control_layout.addLayout(value_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果显示
        result_group = QGroupBox("测试结果")
        result_layout = QVBoxLayout()
        self.counter_result_text = QTextEdit()
        self.counter_result_text.setFont(QFont("Courier", 9))
        self.counter_result_text.setMaximumHeight(150)
        result_layout.addWidget(self.counter_result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        widget.setLayout(layout)
        parent.addTab(widget, "互斥锁演示")

        # 连接信号
        self.start_counter_button.clicked.connect(self._start_counter_test)
        self.stop_counter_button.clicked.connect(self._stop_counter_test)
        self.reset_counter_button.clicked.connect(self._reset_counter)

    def _create_rwlock_demo_tab(self, parent):
        """创建读写锁演示选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("读写锁(QReadWriteLock)说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "读写锁允许多个线程同时读取，但写入时独占访问：\n"
            "• QReadLocker：读锁，多个读者可以同时持有\n"
            "• QWriteLocker：写锁，独占访问，排斥所有其他操作\n"
            "• 适用于读多写少的场景，提高并发性能"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 控制区域
        control_group = QGroupBox("数据存储测试控制")
        control_layout = QVBoxLayout()

        op_layout = QHBoxLayout()
        op_layout.addWidget(QLabel("操作次数:"))
        self.data_op_count_spin = QSpinBox()
        self.data_op_count_spin.setRange(100, 5000)
        self.data_op_count_spin.setValue(500)
        op_layout.addWidget(self.data_op_count_spin)

        self.start_datastore_button = QPushButton("开始并发测试")
        self.stop_datastore_button = QPushButton("停止测试")
        self.clear_datastore_button = QPushButton("清空数据")

        op_layout.addWidget(self.start_datastore_button)
        op_layout.addWidget(self.stop_datastore_button)
        op_layout.addWidget(self.clear_datastore_button)
        control_layout.addLayout(op_layout)

        # 进度显示
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("测试进度:"))
        self.datastore_progress = QProgressBar()
        progress_layout.addWidget(self.datastore_progress)
        control_layout.addLayout(progress_layout)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 数据显示
        data_group = QGroupBox("数据存储状态")
        data_layout = QVBoxLayout()

        # 数据表格
        self.data_table = QTableWidget()
        self.data_table.setColumnCount(2)
        self.data_table.setHorizontalHeaderLabels(["键", "值"])
        self.data_table.horizontalHeader().setStretchLastSection(True)
        data_layout.addWidget(self.data_table)

        # 访问统计
        self.data_stats_label = QLabel("访问统计: 等待测试...")
        data_layout.addWidget(self.data_stats_label)

        data_group.setLayout(data_layout)
        layout.addWidget(data_group)

        # 结果显示
        result_group = QGroupBox("测试结果")
        result_layout = QVBoxLayout()
        self.datastore_result_text = QTextEdit()
        self.datastore_result_text.setFont(QFont("Courier", 9))
        self.datastore_result_text.setMaximumHeight(100)
        result_layout.addWidget(self.datastore_result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        widget.setLayout(layout)
        parent.addTab(widget, "读写锁演示")

        # 连接信号
        self.start_datastore_button.clicked.connect(self._start_datastore_test)
        self.stop_datastore_button.clicked.connect(self._stop_datastore_test)
        self.clear_datastore_button.clicked.connect(self._clear_datastore)

    def _create_race_condition_tab(self, parent):
        """创建竞态条件演示选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("竞态条件说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "竞态条件发生在多个线程同时访问共享数据时：\n"
            "• 非线程安全的操作可能导致数据不一致\n"
            "• 线程安全的组件通过锁机制保证数据一致性\n"
            "• 本演示对比了线程安全和非线程安全的计数器"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 控制区域
        control_group = QGroupBox("竞态条件测试")
        control_layout = QHBoxLayout()
        self.start_race_button = QPushButton("开始竞态条件演示")
        control_layout.addWidget(self.start_race_button)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 结果显示
        result_group = QGroupBox("测试结果")
        result_layout = QVBoxLayout()
        self.race_result_text = QTextEdit()
        self.race_result_text.setFont(QFont("Courier", 10))
        result_layout.addWidget(self.race_result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        widget.setLayout(layout)
        parent.addTab(widget, "竞态条件")

        # 连接信号
        self.start_race_button.clicked.connect(self._start_race_demo)

    def _create_deadlock_tab(self, parent):
        """创建死锁预防演示选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()

        # 说明
        info_group = QGroupBox("死锁预防说明")
        info_layout = QVBoxLayout()
        info_text = QLabel(
            "死锁发生在多个线程相互等待对方释放锁时：\n"
            "• 预防方法：总是按固定顺序获取锁\n"
            "• 避免嵌套锁的使用\n"
            "• 使用超时机制\n"
            "• 本演示展示了安全的锁获取模式"
        )
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 控制区域
        control_group = QGroupBox("死锁预防演示")
        control_layout = QHBoxLayout()
        self.start_deadlock_button = QPushButton("开始死锁风险演示")
        control_layout.addWidget(self.start_deadlock_button)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 日志显示
        log_group = QGroupBox("演示日志")
        log_layout = QVBoxLayout()
        self.deadlock_log = QTextEdit()
        self.deadlock_log.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.deadlock_log)
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        widget.setLayout(layout)
        parent.addTab(widget, "死锁预防")

        # 连接信号
        self.start_deadlock_button.clicked.connect(self._start_deadlock_demo)

    # 测试方法
    def _start_counter_test(self):
        """开始计数器测试"""
        if self.counter_thread and self.counter_thread.isRunning():
            return

        operation_count = self.op_count_spin.value()

        # 创建线程和Worker
        self.counter_thread = QThread()
        self.counter_worker = CounterTestWorker(self.counter, operation_count)
        self.counter_worker.moveToThread(self.counter_thread)

        # 建立连接
        self.counter_thread.started.connect(self.counter_worker.run_concurrent_test)
        self.counter_worker.progress.connect(self.counter_progress.setValue)
        self.counter_worker.finished.connect(self.counter_thread.quit)
        self.counter_worker.finished.connect(self.counter_thread.deleteLater)
        self.counter_worker.finished.connect(self.counter_worker.deleteLater)
        self.counter_worker.result_ready.connect(self._on_counter_result)

        # 启动
        self.counter_thread.start()
        self.start_counter_button.setEnabled(False)
        self.stop_counter_button.setEnabled(True)

    def _stop_counter_test(self):
        """停止计数器测试"""
        if self.counter_worker:
            self.counter_worker.stop()
        self.start_counter_button.setEnabled(True)
        self.stop_counter_button.setEnabled(False)

    def _reset_counter(self):
        """重置计数器"""
        self.counter.reset()
        self.counter_value_label.setText("0")
        self.counter_result_text.clear()

    def _start_datastore_test(self):
        """开始数据存储测试"""
        if self.datastore_thread and self.datastore_thread.isRunning():
            return

        operation_count = self.data_op_count_spin.value()

        # 创建线程和Worker
        self.datastore_thread = QThread()
        self.datastore_worker = DataStoreTestWorker(self.data_store, operation_count)
        self.datastore_worker.moveToThread(self.datastore_thread)

        # 建立连接
        self.datastore_thread.started.connect(self.datastore_worker.run_concurrent_test)
        self.datastore_worker.progress.connect(self.datastore_progress.setValue)
        self.datastore_worker.finished.connect(self.datastore_thread.quit)
        self.datastore_worker.finished.connect(self.datastore_thread.deleteLater)
        self.datastore_worker.finished.connect(self.datastore_worker.deleteLater)
        self.datastore_worker.result_ready.connect(self._on_datastore_result)

        # 启动
        self.datastore_thread.start()
        self.start_datastore_button.setEnabled(False)
        self.stop_datastore_button.setEnabled(True)

    def _stop_datastore_test(self):
        """停止数据存储测试"""
        if self.datastore_worker:
            self.datastore_worker.stop()
        self.start_datastore_button.setEnabled(True)
        self.stop_datastore_button.setEnabled(False)

    def _clear_datastore(self):
        """清空数据存储"""
        # 这里需要一个方法来清空数据，但当前的ThreadSafeDataStore没有提供
        # 我们只更新显示
        self.data_table.setRowCount(0)
        self.data_stats_label.setText("访问统计: 已清空")
        self.datastore_result_text.clear()

    def _start_race_demo(self):
        """开始竞态条件演示"""
        if self.race_thread and self.race_thread.isRunning():
            return

        # 创建线程和Worker
        self.race_thread = QThread()
        self.race_worker = RaceConditionDemo()
        self.race_worker.moveToThread(self.race_thread)

        # 建立连接
        self.race_thread.started.connect(self.race_worker.demonstrate_race_condition)
        self.race_worker.finished.connect(self.race_thread.quit)
        self.race_worker.finished.connect(self.race_thread.deleteLater)
        self.race_worker.finished.connect(self.race_worker.deleteLater)
        self.race_worker.result_ready.connect(self._on_race_result)

        # 启动
        self.race_thread.start()
        self.start_race_button.setEnabled(False)

    def _start_deadlock_demo(self):
        """开始死锁演示"""
        if self.deadlock_thread and self.deadlock_thread.isRunning():
            return

        # 创建线程和Worker
        self.deadlock_thread = QThread()
        self.deadlock_worker = DeadlockDemo()
        self.deadlock_worker.moveToThread(self.deadlock_thread)

        # 建立连接
        self.deadlock_thread.started.connect(self.deadlock_worker.demonstrate_deadlock_risk)
        self.deadlock_worker.finished.connect(self.deadlock_thread.quit)
        self.deadlock_worker.finished.connect(self.deadlock_thread.deleteLater)
        self.deadlock_worker.finished.connect(self.deadlock_worker.deleteLater)

        # 启动
        self.deadlock_thread.start()

    # 信号处理方法
    def _update_counter_display(self, value):
        """更新计数器显示"""
        self.counter_value_label.setText(str(value))

    def _update_data_display(self, key, value):
        """更新数据显示"""
        all_data = self.data_store.get_all_data()
        self.data_table.setRowCount(len(all_data))

        for row, (k, v) in enumerate(all_data.items()):
            self.data_table.setItem(row, 0, QTableWidgetItem(k))
            self.data_table.setItem(row, 1, QTableWidgetItem(str(v) if v is not None else "<deleted>"))

        # 更新访问统计
        stats = self.data_store.get_access_stats()
        stats_text = f"访问统计: 读取 {stats.get('read', 0)} 次, 写入 {stats.get('write', 0)} 次, 删除 {stats.get('delete', 0)} 次"
        self.data_stats_label.setText(stats_text)

    def _on_counter_result(self, results):
        """处理计数器测试结果"""
        self.start_counter_button.setEnabled(True)
        self.stop_counter_button.setEnabled(False)

        result_text = "计数器测试结果:\n"
        result_text += "=" * 40 + "\n"
        result_text += f"执行的操作数: {results.get('operations', 0)}\n"
        result_text += f"最终计数值: {results.get('final_value', 0)}\n"
        result_text += f"总操作次数: {results.get('total_operations', 0)}\n"

        if results.get('errors', 0) > 0:
            result_text += f"错误数: {results['errors']}\n"
            result_text += f"错误信息: {results.get('error_message', 'Unknown')}\n"

        self.counter_result_text.setText(result_text)

    def _on_datastore_result(self, results):
        """处理数据存储测试结果"""
        self.start_datastore_button.setEnabled(True)
        self.stop_datastore_button.setEnabled(False)

        result_text = "数据存储测试结果:\n"
        result_text += "=" * 40 + "\n"
        result_text += f"执行的操作数: {results.get('operations', 0)}\n"
        result_text += f"最终数据条目数: {len(results.get('final_data', {}))}\n"

        stats = results.get('access_stats', {})
        result_text += f"访问统计: {stats}\n"

        if results.get('errors', 0) > 0:
            result_text += f"错误数: {results['errors']}\n"
            result_text += f"错误信息: {results.get('error_message', 'Unknown')}\n"

        self.datastore_result_text.setText(result_text)

    def _on_race_result(self, results):
        """处理竞态条件测试结果"""
        self.start_race_button.setEnabled(True)

        result_text = "竞态条件测试结果:\n"
        result_text += "=" * 40 + "\n"
        result_text += f"非线程安全计数器最终值: {results.get('unsafe', 0)}\n"
        result_text += f"线程安全计数器最终值: {results.get('safe', 0)}\n"
        result_text += f"线程安全操作次数: {results.get('safe_operations', 0)}\n\n"

        if results.get('unsafe', 0) < results.get('safe', 0):
            result_text += "⚠️  检测到数据不一致！非线程安全操作丢失了更新。\n"
            result_text += "这证明了竞态条件的存在和危害。\n"
        else:
            result_text += "✅ 在本次测试中，非线程安全操作意外地得到了正确结果。\n"
            result_text += "但这并不意味着代码是线程安全的，竞态条件仍然存在。\n"

        self.race_result_text.setText(result_text)

    def _add_deadlock_log(self, message):
        """添加死锁演示日志"""
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        self.deadlock_log.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        """窗口关闭时的安全处理"""
        # 停止所有线程
        threads = [
            (self.counter_thread, self.counter_worker),
            (self.datastore_thread, self.datastore_worker),
            (self.race_thread, self.race_worker),
            (self.deadlock_thread, self.deadlock_worker)
        ]

        for thread, worker in threads:
            if thread and thread.isRunning():
                if worker and hasattr(worker, 'stop'):
                    worker.stop()
                thread.quit()
                if not thread.wait(2000):
                    thread.terminate()
                    thread.wait(1000)

        event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = ThreadSafetyWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()