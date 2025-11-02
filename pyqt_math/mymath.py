#定一个数学计算类,包括:加法、减法、乘法和除法

from loguru import logger
import sys
#logger.remove()
handle_id = logger.add("math.log", rotation="1 MB", retention="10 days", level="ERROR")
# logger.add(sys.stderr, 
#            format="{time} - <level>{message}</level>",
           
#            )
# logger.info("开始定义数学计算类")
# logger.debug("正在定义数学计算类")
# logger.warning("数学计算类定义完成")
# logger.error("数学计算类定义失败")
class MyMath:
    def add(self, a, b):
        """返回两个数的和"""
        return a + b

    def subtract(self, a, b):
        """返回两个数的差"""
        return a - b

    def multiply(self, a, b):
        """返回两个数的积"""
        return a * b

    def divide(self, a, b):
        """返回两个数的商"""
        # if b == 0:
        #     raise ValueError("除数不能为零")
        # return a / b
        try:
            return a / b
        except ZeroDivisionError:
            logger.error("除数不能为零",exception=True)
            return None
        except TypeError:
            logger.error("除数必须是数字",exception=True)
            return None
        except Exception as e:
            logger.error(f"发生未知错误: {e}",exception=True)
            return None
    def power(self, a, b):
        """返回a的b次方"""
        return a ** b
    def sqrt(self, a):
        """返回a的平方根"""
        if a < 0:
            raise ValueError("不能对负数开平方")
        return a ** 0.5


if __name__ == "__main__":
    # 测试代码
    math = MyMath()
    
    print(math.divide(4, 2))
    print(math.divide(4, 0))
    
    
    
        
    