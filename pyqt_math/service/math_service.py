from abc import ABC, abstractmethod
from typing import Optional

class IMathService(ABC):
    """数学运算服务抽象接口"""
    
    @abstractmethod
    def divide(self, a: float, b: float) -> Optional[float]:
        """
        除法运算抽象方法
        
        Args:
            a: 被除数
            b: 除数
            
        Returns:
            商(float)或None(当运算失败时)
            
        Raises:
            ValueError: 当输入参数非法时
        """
        pass

    @abstractmethod
    def add(self, a: float, b: float) -> float:
        """加法运算抽象方法"""
        pass

    @abstractmethod
    def subtract(self, a: float, b: float) -> float:
        """减法运算抽象方法"""
        pass

    @abstractmethod
    def multiply(self, a: float, b: float) -> float:
        """乘法运算抽象方法"""
        pass