import multiprocessing
import time

def compute_task(n):
    """
    模拟计算密集型任务
    :param n: 计算的范围上限，即计算 0 到 n-1 的平方和
    :return: 平方和的结果
    """
    # 打印当前子进程的名称和状态
    print(f"子进程 {multiprocessing.current_process().name} 开始计算")
    # 计算 0 到 n-1 的平方和
    total = sum(i * i for i in range(n))
    # 打印当前子进程的完成状态
    print(f"子进程 {multiprocessing.current_process().name} 完成计算")
    return total

def main():
    """
    主函数，负责启动多进程并行计算任务
    """
    # 记录程序开始时间
    start = time.perf_counter()
    
    # 获取当前系统的 CPU 核心数
    process_count = multiprocessing.cpu_count()
    print(f"使用 {process_count} 个进程")
    
    # 为每个进程分配相同的计算任务（计算 10_000_000 的平方和）
    numbers = [10_000_000] * process_count
    
    # 创建进程池，进程数量等于 CPU 核心数
    # 使用 `with` 语句确保进程池在任务完成后自动关闭
    with multiprocessing.Pool(process_count) as pool:
        # 使用 `pool.map` 方法将任务分配给进程池中的进程并行执行
        # `compute_task` 是任务函数，`numbers` 是任务参数列表
        results = pool.map(compute_task, numbers)
    
    # 记录程序结束时间
    end = time.perf_counter()
    
    # 打印总耗时和所有进程的结果总和
    print(f"总耗时: {end - start:.2f} 秒")
    print(f"结果总和: {sum(results)}")

if __name__ == '__main__':
    """
    程序入口，确保主函数只在直接运行脚本时执行
    """
    main()

#---
#
#### **关键注释说明**
#
#1. **`multiprocessing.Pool` 的使用方法**  
#   - `Pool` 是进程池，用于管理多个进程的创建和销毁。
#   - `process_count` 指定进程池中的进程数量，通常设置为 CPU 核心数。
#   - `with` 语句确保进程池在任务完成后自动释放资源。
#
#2. **`pool.map` 的任务分配**  
#   - `pool.map(func, iterable)` 将 `iterable` 中的每个元素作为参数传递给 `func`，并分配到不同的进程中执行。
#   - 这里是每个进程计算 `10_000_000` 的平方和。
#
#3. **`if __name__ == '__main__':` 的作用**  
#   - 确保 `main()` 只在直接运行脚本时执行，避免在模块导入时意外启动多进程。
#
#4. **计算任务的拆分**  
#   - 每个进程独立计算 `10_000_000` 的平方和，最后汇总结果。
#
#5. **性能统计**  
#   - 使用 `time.perf_counter()` 精确测量程序运行时间。
#
#---
#
#### **输出示例**
#假设运行在 4 核 CPU 上，输出可能如下：
#```
#使用 4 个进程
#子进程 ForkPoolWorker-1 开始计算
#子进程 ForkPoolWorker-2 开始计算
#子进程 ForkPoolWorker-3 开始计算
#子进程 ForkPoolWorker-4 开始计算
#子进程 ForkPoolWorker-1 完成计算
#子进程 ForkPoolWorker-2 完成计算
#子进程 ForkPoolWorker-3 完成计算
#子进程 ForkPoolWorker-4 完成计算
#总耗时: 2.34 秒
#结果总和: 1333333333333333000000000
#```
#
#---
#
#### **适用场景**
#- 适合计算密集型任务（如数学计算、数据分析）。
#- 不适合 I/O 密集型任务（如文件读写、网络请求），因为多进程的开销可能抵消性能提升。
#
#如果需要进一步优化，可以调整任务分配策略或结合其他并发模型（如多线程 + 多进程）。
#
#**Generation complete!** Please review the code suggestions above.
#






#import multiprocessing
#import time
#
#def compute_task(n):
#    """模拟计算密集型任务"""
#    print(f"子进程 {multiprocessing.current_process().name} 开始计算")
#    total = sum(i * i for i in range(n))
#    print(f"子进程 {multiprocessing.current_process().name} 完成计算")
#    return total
#
#def main():
#    start = time.perf_counter()
#    process_count = multiprocessing.cpu_count()  # 获取 CPU 核心数
#    print(f"使用 {process_count} 个进程")
#    numbers = [10_000_000] * process_count  # 为每个进程分配任务
#    #breakpoint()
#    with multiprocessing.Pool(process_count) as pool:
#        results = pool.map(compute_task, numbers)
#
#    end = time.perf_counter()
#    print(f"总耗时: {end - start:.2f} 秒")
#    print(f"结果总和: {sum(results)}")
#
#if __name__ == '__main__':
#    main()

