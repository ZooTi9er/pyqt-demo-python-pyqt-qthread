"""PyQt6 演示应用主入口

该模块包含应用的主入口和核心窗口实现
"""
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import QFile, QTextStream
from app.config.settings import WINDOW_TITLE, WINDOW_SIZE
from app.views.main_window import MainWindowUI
from app.controllers.main_controller import MainController

class MainWindow(QMainWindow):
    """主窗口类"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        self.setGeometry(100, 100, *WINDOW_SIZE)
        
        # 设置主窗口内容
        self.main_ui = MainWindowUI()
        self.setCentralWidget(self.main_ui)
        
        # 初始化控制器
        self.controller = MainController(self.main_ui)
        
        # 加载样式表
        self.load_stylesheet()
        
    def load_stylesheet(self):
        """加载样式表"""
        style_file = QFile(":/resources/styles/main_style.qss")
        if style_file.open(QFile.OpenModeFlag.ReadOnly | QFile.OpenModeFlag.Text):
            stream = QTextStream(style_file)
            self.setStyleSheet(stream.readAll())
            style_file.close()
        
def main():
    """应用主入口"""
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    # 进入主事件循环
    sys.exit(app.exec())

if __name__ == "__main__":
    main()