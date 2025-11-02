"""主窗口UI组件实现

该模块定义了PyQt6演示应用的主窗口界面组件，包括输入区域、按钮区域和输出区域。
负责用户界面的初始化和基本交互逻辑。
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit,
    QTextEdit, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

class MainWindowUI(QWidget):
    """主窗口UI组件类
    
    该类负责创建和管理应用程序的主窗口界面，包括UI元素的初始化、布局设置
    以及基本的事件处理函数。
    """
    
    # 自定义信号：当用户选择文件时触发，传递文件路径
    file_selected = pyqtSignal(str)
    
    def __init__(self):
        """初始化主窗口UI组件
        
        设置UI界面并连接信号与槽函数。
        """
        super().__init__()
        # 初始化UI界面元素和布局
        self.init_ui()
        
        # 连接信号与槽函数
        self.submit_btn.clicked.connect(self.on_submit)
        self.clear_btn.clicked.connect(self.on_clear)
        self.file_btn.clicked.connect(self.on_file_select)

    def on_submit(self):
        """处理提交按钮点击事件
        
        当用户点击提交按钮时，此方法会被调用，再次触发clicked信号，
        以便外部控制器可以捕获并处理此事件。
        """
        self.submit_btn.clicked.emit()

    def on_clear(self):
        """处理清空按钮点击事件
        
        当用户点击清空按钮时，此方法会被调用，再次触发clicked信号，
        以便外部控制器可以捕获并处理此事件。
        """
        self.clear_btn.clicked.emit()

    def on_file_select(self):
        """处理文件选择按钮点击事件
        
        当用户点击选择文件按钮时，调用get_file_path方法打开文件选择对话框，
        并在用户选择文件后发出file_selected信号。
        """
        file_path = self.get_file_path()
        if file_path:
            self.file_selected.emit(file_path)
        
    def init_ui(self):
        """初始化UI界面
        
        创建所有UI元素，设置布局，并组装成完整的界面。
        """
        # 创建主垂直布局
        main_layout = QVBoxLayout()
        
        # 创建并设置标题标签
        title = QLabel("PyQt6 演示应用")
        title.setFont(QFont("Arial", 20))  # 设置字体和大小
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)  # 设置文本居中对齐
        
        # 创建输入区域的水平布局
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()  # 创建单行文本输入框
        self.input_field.setPlaceholderText("请输入内容...")  # 设置占位文本
        input_layout.addWidget(self.input_field)  # 将输入框添加到布局中
        
        # 创建按钮区域的水平布局
        button_layout = QHBoxLayout()
        self.submit_btn = QPushButton("提交")  # 创建提交按钮
        self.clear_btn = QPushButton("清空")  # 创建清空按钮
        self.file_btn = QPushButton("选择文件")  # 创建选择文件按钮
        button_layout.addWidget(self.submit_btn)  # 添加提交按钮到布局
        button_layout.addWidget(self.clear_btn)  # 添加清空按钮到布局
        button_layout.addWidget(self.file_btn)  # 添加选择文件按钮到布局
        
        # 创建输出文本区域
        self.output_area = QTextEdit()  # 创建多行文本编辑框
        self.output_area.setReadOnly(True)  # 设置为只读模式
        
        # 组装主布局
        main_layout.addWidget(title)  # 添加标题
        main_layout.addLayout(input_layout)  # 添加输入区域
        main_layout.addLayout(button_layout)  # 添加按钮区域
        main_layout.addWidget(self.output_area)  # 添加输出区域
        
        # 设置窗口的主布局
        self.setLayout(main_layout)
        
    def get_file_path(self):
        """打开文件选择对话框
        
        显示文件选择对话框，允许用户选择文件，并返回选择的文件路径。
        
        Returns:
            str: 用户选择的文件路径，如果用户取消选择则返回空字符串
        """
        file_path, _ = QFileDialog.getOpenFileName(
            self,  # 父窗口
            "选择文件",  # 对话框标题
            "",  # 默认目录（当前目录）
            "All Files (*);;Text Files (*.txt)"  # 文件过滤器
        )
        if file_path:
            self.file_selected.emit(file_path)