# 附录：PyQt 线程与 YOLO 应用高性能编程完全指南 - 完整代码示例

本附录包含在主文档中精简的完整代码示例，供读者参考和运行。

## Python threading 模块基础 - 完整示例

### 基本线程创建和启动

```python
import threading
import time
import random
from typing import List

def simple_worker(worker_id: int) -> None:
    """简单的工作线程函数"""
    print(f"工作线程 {worker_id} 开始运行")
    # 模拟耗时操作
    time.sleep(random.uniform(0.5, 2.0))
    print(f"工作线程 {worker_id} 完成任务")

# 创建并启动多个线程
def basic_threading_example() -> None:
    """基础多线程示例"""
    threads: List[threading.Thread] = []

    # 创建 3 个工作线程
    for i in range(3):
        thread = threading.Thread(target=simple_worker, args=(i+1,))
        threads.append(thread)
        thread.start()  # 启动线程
        print(f"主线程：启动了工作线程 {i+1}")

    # 等待所有线程完成
    for thread in threads:
        thread.join()  # 阻塞等待线程结束

    print("主线程：所有工作线程已完成")

if __name__ == "__main__":
    basic_threading_example()
```

### 线程类继承方式

```python
import threading
import time
from typing import Optional

class CountingThread(threading.Thread):
    """计数线程类"""

    def __init__(self, thread_name: str, max_count: int):
        super().__init__()
        self.thread_name: str = thread_name
        self.max_count: int = max_count
        self.current_count: int = 0

    def run(self) -> None:
        """线程执行的主方法"""
        print(f"{self.thread_name} 开始计数")

        for i in range(1, self.max_count + 1):
            self.current_count = i
            print(f"{self.thread_name}: {i}")
            time.sleep(0.1)  # 模拟工作

        print(f"{self.thread_name} 计数完成")

def class_based_threading() -> None:
    """基于类的多线程示例"""
    # 创建多个计数线程
    thread1 = CountingThread("线程A", 5)
    thread2 = CountingThread("线程B", 3)

    # 启动线程
    thread1.start()
    thread2.start()

    # 等待完成
    thread1.join()
    thread2.join()

    print("所有计数线程已完成")

if __name__ == "__main__":
    class_based_threading()
## Python GIL (全局解释器锁) 的影响 - 完整示例

### GIL 概念演示

```python
import threading
import time
import multiprocessing
from typing import Tuple, Any, List

def cpu_bound_task(n: int) -> int:
    """CPU 密集型任务"""
    while n > 0:
        n -= 1
    return n

def measure_time(func: Any, *args: Any) -> Tuple[Any, float]:
    """测量执行时间"""
    start_time = time.time()
    result = func(*args)
    end_time = time.time()
    return result, end_time - start_time

def single_thread_test() -> float:
    """单线程测试"""
    print("单线程 CPU 密集型任务测试...")
    n = 100_000_000
    _, duration = measure_time(cpu_bound_task, n)
    print(f"单线程耗时: {duration:.2f} 秒")
    return duration

def multi_thread_test() -> float:
    """多线程测试（受 GIL 影响）"""
    print("多线程 CPU 密集型任务测试...")
    n = 100_000_000
    threads: List[threading.Thread] = []
    start_time = time.time()

    # 创建 2 个线程分别处理一半任务
    for i in range(2):
        thread = threading.Thread(target=cpu_bound_task, args=(n//2,))
        threads.append(thread)
        thread.start()

    # 等待所有线程完成
    for thread in threads:
        thread.join()

    duration = time.time() - start_time
    print(f"多线程耗时: {duration:.2f} 秒")
    return duration

def multi_process_test() -> float:
    """多进程测试（绕过 GIL）"""
    print("多进程 CPU 密集型任务测试...")
    n = 100_000_000
    processes: List[multiprocessing.Process] = []
    start_time = time.time()

    # 创建 2 个进程分别处理一半任务
    for i in range(2):
        process = multiprocessing.Process(target=cpu_bound_task, args=(n//2,))
        processes.append(process)
        process.start()

    # 等待所有进程完成
    for process in processes:
        process.join()

    duration = time.time() - start_time
    print(f"多进程耗时: {duration:.2f} 秒")
    return duration

if __name__ == "__main__":
    print("=== GIL 影响演示 ===")

    single_time = single_thread_test()
    multi_thread_time = multi_thread_test()
    multi_process_time = multi_process_test()

    print(f"\n性能对比:")
    print(f"单线程: {single_time:.2f}s")
    print(f"多线程: {multi_thread_time:.2f}s (提升: {single_time/multi_thread_time:.2f}x)")
    print(f"多进程: {multi_process_time:.2f}s (提升: {single_time/multi_process_time:.2f}x)")
```