from typing import Optional
from .math_service import IMathService
from mymath import MyMath
from loguru import logger

class BasicMathService(IMathService):
    """基础数学运算服务实现"""
    
    def __init__(self):
        self._math = MyMath()
        
    def divide(self, a: float, b: float) -> Optional[float]:
        try:
            return self._math.divide(a, b)
        except Exception as e:
            logger.error(f"除法运算失败: {e}")
            return None
            
    def add(self, a: float, b: float) -> float:
        return self._math.add(a, b)
        
    def subtract(self, a: float, b: float) -> float:
        return self._math.subtract(a, b)
        
    def multiply(self, a: float, b: float) -> float:
        return self._math.multiply(a, b)