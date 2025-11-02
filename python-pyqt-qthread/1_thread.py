from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel
from PyQt5.QtCore import QObject, QThread, pyqtSignal
import sys
import time

class SimpleWorker(QObject):
    """
    简化的工作类，包含基本的任务执行
    """
    # 定义基本信号
    progress = pyqtSignal(int)      # 进度信号 (0-100%)
    finished = pyqtSignal(str)      # 完成信号，传递结果
    error = pyqtSignal(str)         # 错误信号
    
    def run_task(self):
        """简单的模拟任务：分5步，每步20%进度"""
        try:
            for i in range(5):
                time.sleep(1)  # 模拟耗时操作
                self.progress.emit((i + 1) * 20)  # 发送进度信号：20%, 40%, 60%, 80%, 100%
            
            # 任务完成，发送结果
            self.finished.emit("后台任务完成！")
        except Exception as e:
            # 捕获异常并发出错误信号
            self.error.emit(f"任务执行出错: {str(e)}")

class MySimpleAppThread(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("1_simple_thread1.py - 多线程示例")
        self.setGeometry(100, 100, 350, 250)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # 原有的按钮和标签
        self.button = QPushButton("点击我！")
        self.label = QLabel("按钮未点击")
        self.init_button = QPushButton("初始化")
        
        # 新增的多线程相关控件
        self.task_button = QPushButton("后台任务")
        self.progress_label = QLabel("任务进度: 等待开始")

        # 添加控件到布局
        layout.addWidget(self.button)
        layout.addWidget(self.label)
        layout.addWidget(self.init_button)
        layout.addWidget(self.task_button)
        layout.addWidget(self.progress_label)

        # 连接信号和槽
        self.button.clicked.connect(self.on_button_clicked)
        self.init_button.clicked.connect(self.on_init_button_clicked)
        self.task_button.clicked.connect(self.on_task_button_clicked)
        
        # 初始化线程和工作者对象
        self.thread = None
        self.worker = None
        
    def on_button_clicked(self):
        """原有按钮点击处理"""
        self.label.setText("按钮已被点击！")
        print("按钮被点击了！")
        
    def on_init_button_clicked(self):
        """原有初始化按钮处理"""
        self.label.setText("按钮未点击")
        
    def on_task_button_clicked(self):
        """后台任务按钮点击处理"""
        # 禁用按钮，防止重复点击
        self.task_button.setEnabled(False)
        self.progress_label.setText("任务进度: 开始执行...")
        
        # Step 1: 创建线程和工作对象
        self.thread = QThread()
        self.worker = SimpleWorker()
        
        # Step 2: 将工作对象移到线程中
        self.worker.moveToThread(self.thread)
        
        # Step 3: 连接信号和槽
        # 线程启动时执行任务
        self.thread.started.connect(self.worker.run_task)
        
        # 进度信号连接
        self.worker.progress.connect(self.update_progress)
        
        # 完成信号连接
        self.worker.finished.connect(self.on_task_finished)
        
        # 错误信号连接
        self.worker.error.connect(self.on_task_error)
        
        # 线程和对象的清理
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.on_thread_finished)
        
        # Step 4: 启动线程
        self.thread.start()
        
    def update_progress(self, value):
        """更新进度显示"""
        self.progress_label.setText(f"任务进度: {value}%")
        
    def on_task_finished(self, result):
        """任务完成处理"""
        self.progress_label.setText(f"任务进度: {result}")
        print(f"任务完成: {result}")
        
    def on_task_error(self, error_msg):
        """任务错误处理"""
        self.progress_label.setText(f"任务错误: {error_msg}")
        print(f"任务错误: {error_msg}")
        
    def on_thread_finished(self):
        """线程完成后的清理工作"""
        # 重新启用任务按钮
        self.task_button.setEnabled(True)
        # 清理引用
        self.thread = None
        self.worker = None

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MySimpleAppThread()
    window.show()
    sys.exit(app.exec_())