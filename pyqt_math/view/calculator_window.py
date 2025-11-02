"""计算器主窗口模块"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout,
    QLineEdit, QPushButton, QLabel
)
from view_model.calculator_vm import CalculatorViewModel

class CalculatorWindow(QMainWindow):
    """计算器主窗口"""

    def __init__(self, view_model: CalculatorViewModel):
        super().__init__()
        self._view_model = view_model
        self._init_ui()
        self._connect_signals()

    def _init_ui(self) -> None:
        """初始化界面组件"""
        self.setWindowTitle("重构版计算器")
        self.setFixedSize(300, 200)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        self.input1 = QLineEdit()
        self.input1.setPlaceholderText("请输入第一个数字")
        layout.addWidget(self.input1)

        self.input2 = QLineEdit()
        self.input2.setPlaceholderText("请输入第二个数字")
        layout.addWidget(self.input2)

        self.calc_btn = QPushButton("计算")
        layout.addWidget(self.calc_btn)

        self.result_label = QLabel("结果: ")
        layout.addWidget(self.result_label)

        central_widget.setLayout(layout)

    def _connect_signals(self) -> None:
        """连接信号与槽"""
        self.calc_btn.clicked.connect(self._on_calculate)
        self._view_model.result_changed.connect(self.result_label.setText)
        self._view_model.error_occurred.connect(self.result_label.setText)

    def _on_calculate(self) -> None:
        """计算按钮点击处理"""
        a = self.input1.text()
        b = self.input2.text()
        self._view_model.calculate(a, b)
