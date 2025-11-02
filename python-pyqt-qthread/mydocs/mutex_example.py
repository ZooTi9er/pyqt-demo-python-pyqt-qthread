#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyQt QMutex 资源同步示例
演示如何使用 QMutex 保护共享资源，防止竞态条件

这个示例模拟银行账户系统，展示了：
1. 竞态条件问题（无锁版本）
2. 使用 QMutex 解决并发访问问题
3. 生产者-消费者模式
4. 读写锁的使用

作者：Claude AI
创建时间：2025-10-28
"""

import sys
import time
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QLabel, QPushButton, QTextEdit,
                            QTableWidget, QTableWidgetItem, QGroupBox,
                            QTabWidget, QHeaderView, QSpinBox, QCheckBox)
from PyQt5.QtCore import QThread, QMutex, QReadWriteLock, pyqtSignal, QObject, Qt
from PyQt5.QtGui import QFont, QTextCursor


class BankAccount:
    """银行账户类 - 无锁版本（存在竞态条件）"""

    def __init__(self, initial_balance=1000):
        self.balance = initial_balance
        self.transaction_history = []

    def check_balance(self):
        """检查余额"""
        return self.balance

    def withdraw(self, amount, person_name):
        """取款操作"""
        current_balance = self.check_balance()
        time.sleep(0.1)  # 模拟处理时间

        if current_balance >= amount:
            # 模拟网络延迟和处理时间
            time.sleep(0.05)
            self.balance -= amount
            self.transaction_history.append(f"{person_name} 取款 {amount}元，余额: {self.balance}元")
            return True, f"成功取款 {amount}元，余额: {self.balance}元"
        else:
            self.transaction_history.append(f"{person_name} 取款失败（余额不足），尝试取 {amount}元，余额: {self.balance}元")
            return False, f"取款失败，余额不足（当前余额: {self.balance}元）"

    def deposit(self, amount, person_name):
        """存款操作"""
        self.balance += amount
        self.transaction_history.append(f"{person_name} 存款 {amount}元，余额: {self.balance}元")
        return True, f"成功存款 {amount}元，余额: {self.balance}元"


class ThreadSafeBankAccount:
    """线程安全的银行账户类 - 使用 QMutex"""

    def __init__(self, initial_balance=1000):
        self.balance = initial_balance
        self.transaction_history = []
        self.mutex = QMutex()  # 互斥锁

    def check_balance(self):
        """检查余额"""
        self.mutex.lock()
        try:
            return self.balance
        finally:
            self.mutex.unlock()

    def withdraw(self, amount, person_name):
        """线程安全的取款操作"""
        self.mutex.lock()
        try:
            current_balance = self.balance
            time.sleep(0.1)  # 模拟处理时间

            if current_balance >= amount:
                time.sleep(0.05)  # 模拟网络延迟
                self.balance -= amount
                self.transaction_history.append(f"{person_name} 取款 {amount}元，余额: {self.balance}元")
                return True, f"成功取款 {amount}元，余额: {self.balance}元"
            else:
                self.transaction_history.append(f"{person_name} 取款失败（余额不足），尝试取 {amount}元，余额: {self.balance}元")
                return False, f"取款失败，余额不足（当前余额: {self.balance}元"

        finally:
            self.mutex.unlock()

    def deposit(self, amount, person_name):
        """线程安全的存款操作"""
        self.mutex.lock()
        try:
            self.balance += amount
            self.transaction_history.append(f"{person_name} 存款 {amount}元，余额: {self.balance}元")
            return True, f"成功存款 {amount}元，余额: {self.balance}元"
        finally:
            self.mutex.unlock()


class ReadWriteBankAccount:
    """读写锁银行账户类 - 使用 QReadWriteLock"""

    def __init__(self, initial_balance=1000):
        self.balance = initial_balance
        self.transaction_history = []
        self.rw_lock = QReadWriteLock()

    def check_balance(self):
        """读操作 - 可以并发"""
        self.rw_lock.lockForRead()
        try:
            return self.balance
        finally:
            self.rw_lock.unlock()

    def withdraw(self, amount, person_name):
        """写操作 - 需要独占访问"""
        self.rw_lock.lockForWrite()
        try:
            current_balance = self.balance
            time.sleep(0.1)

            if current_balance >= amount:
                time.sleep(0.05)
                self.balance -= amount
                self.transaction_history.append(f"{person_name} 取款 {amount}元，余额: {self.balance}元")
                return True, f"成功取款 {amount}元，余额: {self.balance}元"
            else:
                self.transaction_history.append(f"{person_name} 取款失败，余额: {self.balance}元")
                return False, f"取款失败，余额不足（当前余额: {self.balance}元"
        finally:
            self.rw_lock.unlock()

    def deposit(self, amount, person_name):
        """写操作 - 需要独占访问"""
        self.rw_lock.lockForWrite()
        try:
            self.balance += amount
            self.transaction_history.append(f"{person_name} 存款 {amount}元，余额: {self.balance}元")
            return True, f"成功存款 {amount}元，余额: {self.balance}元"
        finally:
            self.rw_lock.unlock()


class TransactionWorker(QObject):
    """交易工作线程"""

    # 定义信号
    transaction_completed = pyqtSignal(str, int, bool, str)  # person_name, amount, success, message
    balance_updated = pyqtSignal(int)  # balance
    log_message = pyqtSignal(str)  # log
    finished = pyqtSignal()

    def __init__(self, account, person_name):
        super().__init__()
        self.account = account
        self.person_name = person_name
        self.is_running = True

    def run_transactions(self):
        """执行一系列交易"""
        for i in range(5):  # 每个人执行5次交易
            if not self.is_running:
                break

            # 随机决定是存款还是取款
            if random.choice([True, False]):
                # 取款
                amount = random.randint(10, 100)
                success, message = self.account.withdraw(amount, self.person_name)
            else:
                # 存款
                amount = random.randint(10, 50)
                success, message = self.account.deposit(amount, self.person_name)

            # 发送信号
            self.transaction_completed.emit(self.person_name, amount, success, message)
            self.balance_updated.emit(self.account.check_balance())
            self.log_message.emit(f"{self.person_name}: {message}")

            time.sleep(random.uniform(0.1, 0.3))  # 随机间隔

        self.finished.emit()

    def stop(self):
        """停止交易"""
        self.is_running = False


class BalanceMonitorWorker(QObject):
    """余额监控线程"""

    balance_updated = pyqtSignal(str, int)  # timestamp, balance
    finished = pyqtSignal()

    def __init__(self, account):
        super().__init__()
        self.account = account
        self.is_running = True

    def monitor_balance(self):
        """监控余额变化"""
        while self.is_running:
            timestamp = time.strftime("%H:%M:%S")
            balance = self.account.check_balance()
            self.balance_updated.emit(timestamp, balance)
            time.sleep(0.2)  # 每200ms检查一次

        self.finished.emit()

    def stop(self):
        """停止监控"""
        self.is_running = False


class MutexExampleWindow(QMainWindow):
    """互斥锁示例主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt QMutex 资源同步示例")
        self.setGeometry(100, 100, 1200, 800)

        # 初始化变量
        self.workers = []
        self.threads = []
        self.monitor_worker = None
        self.monitor_thread = None

        # 设置界面
        self.setup_ui()

    def setup_ui(self):
        """设置用户界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # 标题
        title_label = QLabel("PyQt QMutex 资源同步示例 - 银行账户系统")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 创建标签页
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)

        # 无锁版本标签页
        self.create_unsafe_tab()
        # 互斥锁版本标签页
        self.create_mutex_tab()
        # 读写锁版本标签页
        self.create_rwlock_tab()

        # 日志区域
        log_group = QGroupBox("系统日志")
        log_layout = QVBoxLayout()
        log_group.setLayout(log_layout)

        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(200)
        self.log_text.setPlaceholderText("交易日志将显示在这里...")
        log_layout.addWidget(self.log_text)

        main_layout.addWidget(log_group)

    def create_unsafe_tab(self):
        """创建无锁版本标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)

        # 说明
        info_label = QLabel("⚠️ 无锁版本：存在竞态条件问题，可能导致余额错误")
        info_label.setStyleSheet("color: red; font-weight: bold;")
        layout.addWidget(info_label)

        # 账户信息
        self.create_account_info(layout, "unsafe")

        # 控制按钮
        self.create_control_buttons(layout, "unsafe")

        # 交易历史
        self.create_transaction_table(layout, "unsafe")

        self.tab_widget.addTab(tab, "无锁版本（有问题）")

    def create_mutex_tab(self):
        """创建互斥锁版本标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)

        # 说明
        info_label = QLabel("✅ 互斥锁版本：使用 QMutex 保护共享资源，线程安全")
        info_label.setStyleSheet("color: green; font-weight: bold;")
        layout.addWidget(info_label)

        # 账户信息
        self.create_account_info(layout, "mutex")

        # 控制按钮
        self.create_control_buttons(layout, "mutex")

        # 交易历史
        self.create_transaction_table(layout, "mutex")

        self.tab_widget.addTab(tab, "QMutex 互斥锁版本")

    def create_rwlock_tab(self):
        """创建读写锁版本标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)

        # 说明
        info_label = QLabel("🔒 读写锁版本：使用 QReadWriteLock，允许并发读取")
        info_label.setStyleSheet("color: blue; font-weight: bold;")
        layout.addWidget(info_label)

        # 账户信息
        self.create_account_info(layout, "rwlock")

        # 控制按钮
        self.create_control_buttons(layout, "rwlock")

        # 交易历史
        self.create_transaction_table(layout, "rwlock")

        self.tab_widget.addTab(tab, "QReadWriteLock 版本")

    def create_account_info(self, layout, prefix):
        """创建账户信息显示"""
        info_group = QGroupBox("账户信息")
        info_layout = QHBoxLayout()
        info_group.setLayout(info_layout)

        # 初始余额设置
        balance_layout = QHBoxLayout()
        balance_layout.addWidget(QLabel("初始余额:"))
        initial_balance_spin = QSpinBox()
        initial_balance_spin.setRange(100, 10000)
        initial_balance_spin.setValue(1000)
        initial_balance_spin.setSuffix(" 元")
        balance_layout.addWidget(initial_balance_spin)

        # 当前余额显示
        balance_label = QLabel("当前余额: 1000 元")
        balance_label.setFont(QFont("Arial", 12, QFont.Bold))
        balance_label.setStyleSheet("color: blue;")
        balance_layout.addWidget(balance_label)
        balance_layout.addStretch()

        # 保存引用
        setattr(self, f"{prefix}_initial_balance", initial_balance_spin)
        setattr(self, f"{prefix}_balance_label", balance_label)

        info_layout.addLayout(balance_layout)
        layout.addWidget(info_group)

    def create_control_buttons(self, layout, prefix):
        """创建控制按钮"""
        control_group = QGroupBox("交易控制")
        control_layout = QHBoxLayout()
        control_group.setLayout(control_layout)

        # 交易人数
        people_layout = QVBoxLayout()
        people_layout.addWidget(QLabel("交易人数:"))
        people_spin = QSpinBox()
        people_spin.setRange(2, 10)
        people_spin.setValue(3)
        people_layout.addWidget(people_spin)
        control_layout.addLayout(people_layout)

        # 按钮
        button_layout = QVBoxLayout()

        start_button = QPushButton("开始并发交易")
        start_button.clicked.connect(lambda: self.start_transactions(prefix))
        button_layout.addWidget(start_button)

        stop_button = QPushButton("停止交易")
        stop_button.clicked.connect(lambda: self.stop_transactions(prefix))
        button_layout.addWidget(stop_button)

        monitor_checkbox = QCheckBox("启动余额监控")
        monitor_checkbox.stateChanged.connect(self.toggle_monitor)
        button_layout.addWidget(monitor_checkbox)

        clear_button = QPushButton("清空交易历史")
        clear_button.clicked.connect(lambda: self.clear_history(prefix))
        button_layout.addWidget(clear_button)

        control_layout.addLayout(button_layout)
        control_layout.addStretch()

        # 保存引用
        setattr(self, f"{prefix}_people_spin", people_spin)

        layout.addWidget(control_group)

    def create_transaction_table(self, layout, prefix):
        """创建交易历史表格"""
        history_group = QGroupBox("交易历史")
        history_layout = QVBoxLayout()
        history_group.setLayout(history_layout)

        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["时间", "交易人", "金额", "结果"])
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)

        history_layout.addWidget(table)

        # 保存引用
        setattr(self, f"{prefix}_table", table)

        layout.addWidget(history_group)

    def get_account(self, prefix):
        """获取对应类型的账户对象"""
        if prefix == "unsafe":
            return BankAccount()
        elif prefix == "mutex":
            return ThreadSafeBankAccount()
        elif prefix == "rwlock":
            return ReadWriteBankAccount()
        else:
            return ThreadSafeBankAccount()

    def start_transactions(self, prefix):
        """开始并发交易"""
        # 停止之前的交易
        self.stop_transactions(prefix)

        # 获取初始余额
        initial_balance = getattr(self, f"{prefix}_initial_balance").value()
        people_count = getattr(self, f"{prefix}_people_spin").value()

        # 创建账户
        account = self.get_account(prefix)
        setattr(self, f"{prefix}_account", account)

        # 创建交易人员
        people_names = ["张三", "李四", "王五", "赵六", "钱七", "孙八", "周九", "吴十"]
        selected_people = people_names[:people_count]

        self.log_message(f"开始 {prefix} 账户交易，参与人数: {people_count}")

        # 创建工作线程
        for person_name in selected_people:
            worker = TransactionWorker(account, person_name)
            thread = QThread()

            worker.moveToThread(thread)

            # 连接信号
            thread.started.connect(worker.run_transactions)
            worker.transaction_completed.connect(
                lambda name, amount, success, msg, p=prefix: self.on_transaction_completed(p, name, amount, success, msg)
            )
            worker.balance_updated.connect(
                lambda balance, p=prefix: self.update_balance(p, balance)
            )
            worker.log_message.connect(self.log_message)
            worker.finished.connect(
                lambda: self.on_worker_finished(thread, worker)
            )

            # 保存引用
            self.workers.append(worker)
            self.threads.append(thread)

            # 启动线程
            thread.start()

        # 更新余额显示
        self.update_balance(prefix, initial_balance)

    def stop_transactions(self, prefix):
        """停止交易"""
        # 停止所有工作线程
        for worker in self.workers:
            worker.stop()

        # 等待线程结束
        for thread in self.threads:
            if thread.isRunning():
                thread.quit()
                thread.wait(1000)

        # 清空引用
        self.workers.clear()
        self.threads.clear()

        self.log_message(f"停止了 {prefix} 账户的所有交易")

    def on_transaction_completed(self, prefix, person_name, amount, success, message):
        """交易完成处理"""
        table = getattr(self, f"{prefix}_table")
        row = table.rowCount()
        table.insertRow(row)

        # 添加交易记录
        timestamp = time.strftime("%H:%M:%S")
        table.setItem(row, 0, QTableWidgetItem(timestamp))
        table.setItem(row, 1, QTableWidgetItem(person_name))
        table.setItem(row, 2, QTableWidgetItem(f"{amount}元"))

        result_item = QTableWidgetItem(message)
        if success:
            result_item.setForeground(Qt.green)
        else:
            result_item.setForeground(Qt.red)
        table.setItem(row, 3, result_item)

        # 自动滚动
        table.scrollToBottom()

    def update_balance(self, prefix, balance):
        """更新余额显示"""
        balance_label = getattr(self, f"{prefix}_balance_label")
        balance_label.setText(f"当前余额: {balance}元")

    def on_worker_finished(self, thread, worker):
        """工作线程完成处理"""
        thread.quit()
        thread.wait()
        thread.deleteLater()
        worker.deleteLater()

        # 从列表中移除
        if worker in self.workers:
            self.workers.remove(worker)
        if thread in self.threads:
            self.threads.remove(thread)

    def toggle_monitor(self, state):
        """切换余额监控"""
        if state == Qt.Checked:
            self.start_balance_monitor()
        else:
            self.stop_balance_monitor()

    def start_balance_monitor(self):
        """启动余额监控"""
        if self.monitor_thread is None:
            self.monitor_thread = QThread()
            self.monitor_worker = BalanceMonitorWorker(None)  # 将在具体交易时设置

            self.monitor_worker.moveToThread(self.monitor_thread)

            self.monitor_thread.started.connect(self.monitor_worker.monitor_balance)
            self.monitor_worker.balance_updated.connect(self.log_balance_update)
            self.monitor_worker.finished.connect(self.on_monitor_finished)

            self.monitor_thread.start()

        self.log_message("余额监控已启动")

    def stop_balance_monitor(self):
        """停止余额监控"""
        if self.monitor_worker:
            self.monitor_worker.stop()

        self.log_message("余额监控已停止")

    def log_balance_update(self, timestamp, balance):
        """记录余额更新"""
        self.log_message(f"[监控] {timestamp} - 账户余额: {balance}元")

    def on_monitor_finished(self):
        """监控线程完成"""
        if self.monitor_thread:
            self.monitor_thread.deleteLater()
            self.monitor_thread = None
        if self.monitor_worker:
            self.monitor_worker.deleteLater()
            self.monitor_worker = None

    def clear_history(self, prefix):
        """清空交易历史"""
        table = getattr(self, f"{prefix}_table")
        table.setRowCount(0)
        self.log_message(f"清空了 {prefix} 账户的交易历史")

    def log_message(self, message):
        """添加日志消息"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_text.append(log_entry)

        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭事件"""
        self.stop_transactions("unsafe")
        self.stop_transactions("mutex")
        self.stop_transactions("rwlock")
        self.stop_balance_monitor()
        event.accept()


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = MutexExampleWindow()
    window.show()

    print("QMutex 资源同步示例启动成功！")
    print("请尝试不同的标签页，观察有无锁机制的差异。")
    print("建议先在无锁版本运行，观察可能出现的余额错误。")

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()