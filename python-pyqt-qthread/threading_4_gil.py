from concurrent.futures import ThreadPoolExecutor
from time import time
import random

def heavy_computation():
    """
    一个CPU密集型任务，执行多次矩阵乘法。
    """
    size = 50  # Python纯循环慢，矩阵尺寸调小以在合理时间内完成
    # 初始化两个随机矩阵 a 和 b
    a = [[random.random() for _ in range(size)] for _ in range(size)]
    b = [[random.random() for _ in range(size)] for _ in range(size)]

    # 重复执行5次矩阵乘法来增加计算负载
    for _ in range(5):
        # 初始化结果矩阵 c
        c = [[0] * size for _ in range(size)]
        # 执行标准的三重循环矩阵乘法 c = a * b
        for i in range(size):
            for j in range(size):
                for k in range(size):
                    c[i][j] += a[i][k] * b[k][j]
        # 将结果赋值给 a，用于下一次迭代
        a = c
    
    return True

# 记录开始时间
start_time = time()

# 使用线程池执行器来“并发”执行CPU密集型任务
# 假设我们要在4个线程中运行这个任务
with ThreadPoolExecutor(max_workers=4) as executor:
    # 提交4个 heavy_computation 任务
    tasks = [executor.submit(heavy_computation) for _ in range(4)]
    
    # 等待所有任务完成并获取结果
    results = [task.result() for task in tasks]

# 记录结束时间
end_time = time()

# 打印任务执行结果和总耗时
print(f"Tasks results: {results}")
print(f'Elapsed time: {end_time - start_time:.2f}s')