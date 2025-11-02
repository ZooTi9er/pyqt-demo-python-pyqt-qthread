#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
第3课：多线程信号槽 - 解决GUI"冻结"问题
=======================================

这个程序教你如何使用多线程来解决GUI冻结问题，让程序在执行耗时任务时保持响应。

学习目标：
1. 理解为什么需要多线程（基于第2.5课的体验）
2. 学会使用moveToThread模式实现多线程
3. 掌握跨线程安全的信号槽通信
4. 理解主线程和工作线程的分工协作

前置准备：
- 应该已经体验了 02.5_why_multithread.py 的冻结问题
- 理解单线程程序的局限性
- 掌握了基本的信号槽概念

核心比喻：专业餐厅厨房团队
- 主线程（GUI线程）= 主厨 + 服务员
  - 主厨：负责摆盘、装饰、确保菜品美观
  - 服务员：负责与客人交流、接受订单
- 工作线程 = 帮厨团队
  - 切菜师傅：负责食材准备工作（耗时）
  - 烹饪师傅：负责实际烹饪（耗时）
- 信号槽 = 传菜口 + 内部通讯系统
  - 传菜口：工作完成后传递给主厨
  - 通讯系统：协调各个厨师的工作

为什么需要厨房团队分工？
想象一个只有一个厨师的小餐厅：
- 厨师要点单、切菜、烹饪、摆盘、上菜...
- 客人点单后要等很久（GUI冻结）
- 厨师忙得不可开交（CPU被占用）
- 其他客人无法点单（无法响应用户操作）

解决方案：组建厨房团队！
- 服务员专门接待客人（主线程处理用户交互）
- 帮厨们专门准备食材（工作线程处理耗时任务）
- 通过传菜口和通讯系统协调（信号槽机制）

运行这个程序，你会看到：
1. 界面保持响应，不会冻结
2. 进度条实时更新
3. 可以正常进行其他操作
4. 耗时任务在后台默默完成
"""

import sys
import time
from PyQt5.QtCore import QObject, pyqtSignal, QThread, QCoreApplication
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton,
                            QLabel, QProgressBar, QTextEdit)
from PyQt5.QtGui import QFont

class KitchenWorker(QObject):
    """
    厨房帮工 - 在后台厨房工作的厨师

    这个类代表厨房团队中的帮厨，他们负责耗时的准备工作。
    他们不在前台出现，只在后台默默工作。

    重要特点：
    1. 继承自QObject（不是QThread）
    2. 包含耗时的业务逻辑
    3. 通过信号与前台通讯
    4. 不包含任何GUI组件
    5. 将被移动到独立的工作线程中
    """

    # === 定义信号：帮厨与主厨的通讯方式 ===
    # 这些信号就像厨房里的通讯系统

    # progress_updated: 进度更新通知
    # 告诉主厨：准备工作进行到多少了
    progress_updated = pyqtSignal(int)

    # task_finished: 任务完成通知
    # 告诉主厨：准备工作完成了，可以摆盘了
    task_finished = pyqtSignal(str)

    def run_long_task(self):
        """
        执行耗时任务 - 帮厨开始准备复杂菜品

        这个方法模拟耗时的厨房准备工作：
        1. 准备食材（循环处理）
        2. 实时汇报进度（发射进度信号）
        3. 完成后通知主厨（发射完成信号）

        这个方法会在工作线程中被调用，不会阻塞前台GUI。
        """
        # 获取当前线程信息，用于调试
        current_thread = QThread.currentThread()
        thread_name = current_thread.objectName() if current_thread.objectName() else "工作线程"

        print(f"👨‍🍳 [{thread_name}] 帮厨开始准备复杂菜品...")
        print(f"📍 预计需要准备100个步骤，每步耗时0.05秒")

        # 模拟耗时的准备工作
        total_steps = 100
        for step in range(1, total_steps + 1):
            # 发射进度更新信号，通知主厨当前进度
            # 这个信号会安全地传递到主线程
            self.progress_updated.emit(step)

            # 模拟耗时操作（切菜、腌制、准备调料等）
            time.sleep(0.05)

            # 每完成10%打印一次日志
            if step % 10 == 0:
                print(f"   📊 [{thread_name}] 准备进度: {step}%")

        # 所有准备工作完成
        print(f"✅ [{thread_name}] 菜品准备完成！通知主厨可以摆盘了")

        # 发射任务完成信号，通知主厨
        self.task_finished.emit("🍽️ 菜品准备完成！主厨可以开始摆盘了")

        print(f"🎉 [{thread_name}] 帮厨工作完成，返回待命状态")

class MainWindow(QWidget):
    """
    主窗口 - 餐厅前台

    这个类代表餐厅的前台，包括主厨和服务员。
    它负责：
    1. 接待客人（处理用户交互）
    2. 接收订单（响应按钮点击）
    3. 协调厨房团队（管理工作线程）
    4. 摆盘上菜（更新GUI显示）

    重要概念：
    - 主线程负责所有GUI操作
    - 通过信号槽与工作线程安全通讯
    - 绝不在主线程执行耗时操作
    """

    # === 定义信号：服务员与厨房的通讯方式 ===
    # start_task_signal: 开始准备菜品的指令
    start_task_signal = pyqtSignal()

    def __init__(self):
        """
        初始化餐厅前台
        """
        super().__init__()
        self.setWindowTitle("第3课：多线程信号槽 - 专业厨房团队")
        self.setGeometry(100, 100, 500, 400)

        print("🏠 餐厅开业，正在组建厨房团队...")

        # === 第1步：准备前台设备 ===
        self.setup_ui()

        # === 第2步：组建厨房团队（关键步骤！） ===
        self.setup_kitchen_team()

        # === 第3步：建立通讯系统 ===
        self.setup_communication_system()

        # === 第4步：厨房开始营业 ===
        self.start_kitchen_operations()

        print("✅ 餐厅准备完成，厨房团队就位！")
        print("💡 现在前台和后厨分工明确，不会再出现客人等待的情况")

    def setup_ui(self):
        """设置前台界面"""
        # 标题
        title_label = QLabel("🍽️ 专业厨房团队演示")
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # 状态显示
        self.status_label = QLabel("🏠 餐厅准备就绪，等待客人点单...")
        self.status_label.setAlignment(Qt.AlignCenter)

        # 控制按钮
        self.start_button = QPushButton("👨‍🍳 开始准备复杂菜品")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)

        # 操作日志
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setReadOnly(True)
        self.log_text.setPlaceholderText("📋 餐厅运营日志将显示在这里...")

        # 设置布局
        layout = QVBoxLayout()
        layout.addWidget(title_label)
        layout.addWidget(QLabel("📊 准备进度："))
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)
        layout.addWidget(self.start_button)
        layout.addWidget(QLabel("📋 运营日志："))
        layout.addWidget(self.log_text)

        self.setLayout(layout)

    def setup_kitchen_team(self):
        """
        组建厨房团队 - 创建工作线程和帮厨

        这是多线程编程的核心步骤：
        1. 创建独立的工作空间（工作线程）
        2. 招聘帮厨（创建Worker对象）
        3. 分配帮厨到独立工作空间（moveToThread）
        """
        print("👥 正在招聘厨房团队...")

        # 1. 创建独立的工作空间（QThread实例）
        # 这就像为帮厨准备一个独立的厨房，不会影响前台
        self.kitchen_thread = QThread()
        self.kitchen_thread.setObjectName("厨房线程")

        print(f"   🏠 创建了独立厨房：{self.kitchen_thread.objectName()}")

        # 2. 招聘帮厨（创建Worker实例）
        # 这是真正干活的人，但还没有分配工作空间
        self.kitchen_worker = KitchenWorker()

        print(f"   👨‍🍳 招聘了帮厨：准备处理耗时任务")

        # 3. 将帮厨分配到独立厨房（关键步骤！）
        # moveToThread()是多线程的核心技术
        # 这确保帮厨的所有操作都在独立线程中执行
        self.kitchen_worker.moveToThread(self.kitchen_thread)

        print(f"   📍 将帮厨分配到独立厨房：所有耗时操作都在后台进行")
        print(f"   ✅ 厨房团队组建完成！")

    def setup_communication_system(self):
        """
        建立通讯系统 - 连接信号槽

        这就像在餐厅里安装通讯设备：
        - 服务员的点单器连接到厨房
        - 厨房的传菜口连接到前台
        - 建立清晰的沟通流程
        """
        print("📡 正在建立餐厅通讯系统...")

        # === 前台到厨房的通讯（服务员 → 帮厨） ===
        # 客人点单 → 通知帮厨开始准备
        self.start_button.clicked.connect(self.on_customer_order)
        self.start_task_signal.connect(self.kitchen_worker.run_long_task)

        print("   📞 前台→厨房：点单器连接到帮厨（服务员 → 帮厨）")

        # === 厨房到前台的通讯（帮厨 → 主厨） ===
        # 帮厨完成工作 → 通知主厨摆盘
        self.kitchen_worker.progress_updated.connect(self.on_progress_update)
        self.kitchen_worker.task_finished.connect(self.on_task_completed)

        print("   📞 厨房→前台：传菜口连接到主厨（帮厨 → 主厨）")

        # === 线程管理通讯 ===
        # 确保餐厅正常关闭时的清理工作
        self.kitchen_thread.finished.connect(self.kitchen_worker.deleteLater)
        self.destroyed.connect(self.cleanup_restaurant)

        print("   📞 管理通讯：餐厅关闭时的清理机制已建立")
        print("   ✅ 通讯系统建立完成！")

    def start_kitchen_operations(self):
        """
        开始厨房运营 - 启动工作线程

        这就像正式开张营业：
        - 启动厨房的工作循环
        - 帮厨开始待命
        - 准备接收订单
        """
        print("🔥 正式开张营业！厨房开始工作...")

        # 启动工作线程的事件循环
        # 这不会立即开始工作，只是让线程准备就绪
        self.kitchen_thread.start()

        main_thread = QThread.currentThread()
        print(f"   ✅ 前台（主线程）ID：{main_thread.objectName()}")
        print(f"   ✅ 厨房（工作线程）ID：{self.kitchen_thread.objectName()}")
        print(f"   ✅ 厨房团队开始待命，准备接收订单")

        self.append_log("🏠 餐厅正式开业！厨房团队就位。")

    def on_customer_order(self):
        """
        处理客人点单 - 开始按钮点击处理

        这个方法展示：
        1. 禁用按钮防止重复点单
        2. 更新界面状态
        3. 通过信号通知厨房开始准备
        """
        print("👤 客人点单：开始准备复杂菜品")

        # 防止重复点击
        self.start_button.setEnabled(False)

        # 更新界面状态
        self.status_label.setText("👨‍🍳 厨房正在准备中，请稍候...")
        self.progress_bar.setValue(0)

        self.append_log("📝 客人点单：开始准备复杂菜品")

        # 关键：通过信号通知厨房开始工作
        # 这不会阻塞前台，服务员可以继续接待其他客人
        print("📞 服务员通知厨房：开始准备菜品")
        self.start_task_signal.emit()

    def on_progress_update(self, percentage: int):
        """
        处理进度更新 - 帮厨汇报工作进度

        这个方法会在主线程中执行，安全地更新GUI。
        参数：percentage - 当前完成的百分比

        这就像帮厨通过传菜口告诉主厨："准备工作进行到80%了"
        """
        print(f"📊 主厨收到进度更新：{percentage}%")

        # 更新进度条
        self.progress_bar.setValue(percentage)

        # 更新状态显示
        self.status_label.setText(f"👨‍🍳 厨房准备中... {percentage}%")

        # 重要更新时记录日志
        if percentage % 20 == 0:
            self.append_log(f"📊 准备进度：{percentage}%")

    def on_task_completed(self, message: str):
        """
        处理任务完成 - 帮厨完成工作

        这个方法会在主线程中执行，安全地更新GUI。
        参数：message - 完成消息

        这就像帮厨通过传菜口说："菜准备好了，可以摆盘了！"
        """
        print(f"🎉 主厨收到完成通知：{message}")

        # 更新界面显示
        self.status_label.setText(message)
        self.progress_bar.setValue(100)

        # 重新启用按钮，允许下次点单
        self.start_button.setEnabled(True)

        # 记录完成日志
        self.append_log(f"✅ {message}")
        self.append_log("🎉 菜品准备完成！可以继续点单。")

    def append_log(self, message: str):
        """添加日志信息"""
        current_time = time.strftime("%H:%M:%S")
        log_message = f"[{current_time}] {message}"
        self.log_text.append(log_message)

    def cleanup_restaurant(self):
        """
        清理餐厅 - 关闭时的清理工作

        确保厨房团队安全关闭，不会留下任何问题。
        """
        print("🚪 餐厅即将关闭，正在清理...")

        if self.kitchen_thread.isRunning():
            print("   🧹 正在关闭厨房...")
            self.kitchen_thread.quit()        # 请求线程退出
            self.kitchen_thread.wait(3000)   # 等待最多3秒

            if self.kitchen_thread.isRunning():
                print("   ⚠️ 厨房关闭超时，强制关闭")
                self.kitchen_thread.terminate()
                self.kitchen_thread.wait(1000)
            else:
                print("   ✅ 厨房安全关闭")

        print("✅ 餐厅清理完成")

# ===== 程序入口 =====
if __name__ == "__main__":
    print("🚀 启动多线程信号槽演示程序")
    print("=" * 70)
    print("📚 今天学习的内容：")
    print("   🎯 解决问题：GUI界面冻结问题")
    print("   🔧 核心技术：moveToThread + 信号槽")
    print("   🏠 核心比喻：专业厨房团队分工协作")
    print("")
    print("   📖 关键概念：")
    print("      1. 主线程（前台）：负责GUI和用户交互")
    print("      2. 工作线程（后厨）：负责耗时任务")
    print("      3. 信号槽（通讯系统）：确保线程安全通讯")
    print("      4. moveToThread：将对象移动到工作线程")
    print("")
    print("   🎯 预期效果：")
    print("      • 界面保持响应，不会冻结")
    print("      • 耗时任务在后台执行")
    print("      • 实时进度更新")
    print("      • 用户体验大幅提升")
    print("=" * 70)

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    print("✅ 程序启动成功！")
    print("💡 请尝试以下操作：")
    print("   • 点击'开始准备复杂菜品'按钮")
    print("   • 观察界面是否保持响应（不会冻结）")
    print("   • 观察进度条的实时更新")
    print("   • 任务完成后可以再次点击按钮")
    print("🔄 餐厅正在营业中...")
    print("=" * 70)

    exit_code = app.exec_()

    print(f"\n🚪 餐厅营业结束，退出代码：{exit_code}")
    print("🎓 学习总结：")
    print("   ✅ 你已经掌握了多线程编程的核心技术！")
    print("   ✅ 理解了主线程和工作线程的分工协作")
    print("   ✅ 学会了通过信号槽实现线程安全通讯")
    print("   ✅ 解决了GUI冻结问题，提升了用户体验")
    print("   📈 下一步：学习企业级多线程应用（第3.5课）")

    sys.exit(exit_code)