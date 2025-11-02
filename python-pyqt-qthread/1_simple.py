from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel
from PyQt5.QtCore import QObject, pyqtSignal
import sys

class MySimpleApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("1.py 示例应用")
        self.setGeometry(100, 100, 300, 200)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        self.button = QPushButton("点击我！")
        self.label = QLabel("按钮未点击")
        self.init_button = QPushButton("初始化")  # 添加初始化按钮


        layout.addWidget(self.button)
        layout.addWidget(self.label)
        layout.addWidget(self.init_button)  # 将初始化按钮添加到布局中

        # 🎯 关键代码：将按钮的点击信号连接到我们的处理函数
        self.button.clicked.connect(self.on_button_clicked)
        self.init_button.clicked.connect(self.on_init_button_clicked)
    def on_button_clicked(self):
        # 更新界面上的标签文本，向用户提供视觉反馈
        self.label.setText("按钮已被点击！")
        # 在控制台输出调试信息，帮助开发者了解事件触发情况
        print("按钮被点击了！")
        
    def on_init_button_clicked(self):
        # 重置界面上的标签文本，将其设置为"按钮未点击"
        self.label.setText("按钮未点击")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MySimpleApp()
    window.show()
    sys.exit(app.exec_())