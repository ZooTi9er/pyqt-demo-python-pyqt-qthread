"""
QMutex 银行账户管理系统 - 教程文档完整示例
来源于：pyqt_qthread_tutorial.md 中的"使用 QMutex 保护共享数据"章节

这个程序演示了如何使用 QMutex 保护共享数据，防止多线程并发访问导致的数据不一致问题。
模拟了一个银行账户管理系统，Alice 和 Bob 同时尝试从同一账户取款。

运行程序后，点击"Withdraw Money!"按钮，Alice 和 Bob 将同时尝试从账户取款。
由于使用了 QMutex 保护，可以确保数据一致性，防止透支。
"""

import logging
import random
import sys
from time import sleep

from PyQt5.QtCore import QMutex, QObject, QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# 配置日志记录
logging.basicConfig(format="%(message)s", level=logging.INFO)

# 全局变量
balance = 100.00  # 账户初始余额
mutex = QMutex()  # 互斥锁，保护共享数据


class AccountManager(QObject):
    """账户管理器，处理银行账户的取款操作"""

    # 定义信号
    finished = pyqtSignal()          # 任务完成信号
    updatedBalance = pyqtSignal()    # 余额更新信号

    def withdraw(self, person, amount):
        """
        从银行账户取款

        Args:
            person (str): 取款人姓名
            amount (float): 取款金额
        """
        logging.info("%s wants to withdraw $%.2f...", person, amount)

        # 使用 global 语句访问全局变量
        global balance

        # 获取锁，保护共享数据
        mutex.lock()

        # 检查余额是否足够
        if balance - amount >= 0:
            sleep(1)  # 模拟处理时间
            balance -= amount
            logging.info("-$%.2f accepted", amount)
        else:
            logging.info("-$%.2f rejected", amount)

        logging.info("===Balance===: $%.2f", balance)

        # 发出余额更新信号
        self.updatedBalance.emit()

        # 释放锁，允许其他线程访问
        mutex.unlock()

        # 发出完成信号
        self.finished.emit()


class Window(QMainWindow):
    """银行账户管理主窗口"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.threads = []  # 存储线程对象，防止被垃圾回收
        self.setupUi()

    def setupUi(self):
        """设置用户界面"""
        self.setWindowTitle("Account Manager")
        self.resize(200, 150)

        # 创建中央部件
        self.centralWidget = QWidget()
        self.setCentralWidget(self.centralWidget)

        # 创建控件
        button = QPushButton("Withdraw Money!")
        button.clicked.connect(self.startThreads)

        # 显示当前余额
        self.balanceLabel = QLabel(f"Current Balance: ${balance:,.2f}")

        # 设置布局
        layout = QVBoxLayout()
        layout.addWidget(self.balanceLabel)
        layout.addWidget(button)
        self.centralWidget.setLayout(layout)

    def createThread(self, person, amount):
        """
        创建工作线程

        Args:
            person (str): 取款人
            amount (float): 取款金额

        Returns:
            QThread: 配置好的工作线程
        """
        # 创建线程和工作对象
        thread = QThread()
        worker = AccountManager()

        # 将工作对象移动到线程
        worker.moveToThread(thread)

        # 连接信号和槽
        thread.started.connect(lambda: worker.withdraw(person, amount))
        worker.updatedBalance.connect(self.updateBalance)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)

        return thread

    def updateBalance(self):
        """更新余额显示"""
        global balance
        self.balanceLabel.setText(f"Current Balance: ${balance:,.2f}")

    def startThreads(self):
        """启动多个线程模拟并发取款"""
        # 清除之前的线程
        self.threads.clear()

        # 生成随机取款金额 (1.00 - 100.00)
        people = {
            "Alice": random.randint(100, 10000) / 100,
            "Bob": random.randint(100, 10000) / 100,
        }

        # 为每个人创建线程
        self.threads = [
            self.createThread(person, amount)
            for person, amount in people.items()
        ]

        # 启动所有线程
        for thread in self.threads:
            thread.start()


def main():
    """主函数"""
    app = QApplication(sys.argv)

    # 创建并显示主窗口
    window = Window()
    window.show()

    print("=" * 50)
    print("QMutex 银行账户管理系统启动")
    print("=" * 50)
    print(f"账户初始余额: ${balance:,.2f}")
    print("点击 'Withdraw Money!' 按钮开始并发取款测试")
    print("观察控制台输出，了解 QMutex 如何防止并发冲突")
    print("=" * 50)

    # 运行应用程序事件循环
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()