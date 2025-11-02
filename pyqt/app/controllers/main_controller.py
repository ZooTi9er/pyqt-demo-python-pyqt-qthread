"""主窗口业务逻辑控制器"""
from typing import Optional
from PyQt6.QtCore import QObject, pyqtSlot
from app.views.main_window import MainWindowUI

class MainController(QObject):
    """主窗口控制器类"""
    
    def __init__(self, ui: MainWindowUI):
        super().__init__()
        self.ui = ui
        self.connect_signals()
        
    def connect_signals(self):
        """连接信号槽"""
        # 按钮点击事件
        self.ui.submit_btn.clicked.connect(self.handle_submit)
        self.ui.clear_btn.clicked.connect(self.handle_clear)
        self.ui.file_btn.clicked.connect(self.ui.on_file_select)
        
        # 文件选择事件
        self.ui.file_selected.connect(self.handle_file_selected)
        
    @pyqtSlot()
    def handle_submit(self):
        """处理提交按钮点击"""
        text = self.ui.input_field.text()
        if text:
            self.ui.output_area.append(f"输入内容: {text}")
        else:
            self.ui.output_area.append("错误: 输入内容为空")
        self.ui.input_field.clear()
            
    @pyqtSlot()
    def handle_clear(self):
        """处理清空按钮点击"""
        self.ui.input_field.clear()
        self.ui.output_area.clear()
        
    @pyqtSlot(str)
    def handle_file_selected(self, file_path: str):
        """处理文件选择"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                self.ui.output_area.append(f"文件内容:\n{content}")
        except Exception as e:
            self.ui.output_area.append(f"错误: {str(e)}")