import sys
from PyQt6.QtWidgets import QApplication
from service.basic_math_service import BasicMathService
from view_model.calculator_vm import CalculatorViewModel
from view.calculator_window import CalculatorWindow

def main():
    # 初始化应用
    app = QApplication(sys.argv)
    
    # 创建服务层和视图模型
    math_service = BasicMathService()
    view_model = CalculatorViewModel(math_service)
    
    # 创建并显示主窗口
    window = CalculatorWindow(view_model)
    window.show()
    
    # 运行应用
    sys.exit(app.exec())

if __name__ == "__main__":
    main()