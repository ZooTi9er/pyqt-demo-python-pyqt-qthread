from PyQt6.QtCore import QObject, pyqtSignal
from typing import Optional
from service.math_service import IMathService

import loguru

loguru.logger.add("logs/calculator.log", rotation="1 MB", retention="10 days", level="DEBUG")

class CalculatorViewModel(QObject):
    """计算器视图模型"""
    
    result_changed = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, math_service: IMathService):
        super().__init__()
        self._math_service = math_service
        self._result: Optional[float] = None
        
    def calculate(self, a_str: str, b_str: str) -> None:
        """执行计算并发射结果信号"""
        try:
            a = float(a_str)
            b = float(b_str)
            loguru.logger.info(f"计算: {a} / {b}")
            
            
            if b == 0:
                self.error_occurred.emit("除数不能为零")
                loguru.logger.error("除数不能为零")
                return
            self._result = self._math_service.divide(a, b)
            loguru.logger.info(f"计算结果: {self._result}")
            
            
            if self._result is None:
                self.error_occurred.emit("计算失败")
                return
            self.result_changed.emit(f"结果: {self._result}")
        except ValueError:
            self.error_occurred.emit("输入无效，请输入数字")
        except Exception as e:
            self.error_occurred.emit(f"计算错误: {e}")
            
    @property
    def result(self) -> Optional[float]:
        """获取计算结果"""
        return self._result