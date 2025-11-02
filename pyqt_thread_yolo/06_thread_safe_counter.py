#!/usr/bin/env python3
"""
06_thread_safe_counter.py
线程安全计数器

这个程序演示了如何使用锁机制来保护共享资源，
确保多线程环境下的数据一致性。
"""

import threading
import time
from collections import defaultdict

class ThreadSafeCounter:
    """线程安全的计数器类"""

    def __init__(self):
        self._value = 0
        self._lock = threading.Lock()
        self._history = []

    def increment(self):
        """线程安全的递增操作"""
        with self._lock:
            old_value = self._value
            time.sleep(0.001)  # 模拟处理时间
            self._value += 1
            new_value = self._value

            # 记录操作历史
            self._history.append({
                'thread': threading.current_thread().ident,
                'operation': 'increment',
                'old_value': old_value,
                'new_value': new_value,
                'timestamp': time.time()
            })

            return new_value

    def decrement(self):
        """线程安全的递减操作"""
        with self._lock:
            old_value = self._value
            time.sleep(0.001)  # 模拟处理时间
            self._value -= 1
            new_value = self._value

            # 记录操作历史
            self._history.append({
                'thread': threading.current_thread().ident,
                'operation': 'decrement',
                'old_value': old_value,
                'new_value': new_value,
                'timestamp': time.time()
            })

            return new_value

    def get_value(self):
        """获取当前值（线程安全）"""
        with self._lock:
            return self._value

    def get_history(self):
        """获取操作历史（线程安全）"""
        with self._lock:
            return self._history.copy()

    def reset(self):
        """重置计数器（线程安全）"""
        with self._lock:
            self._value = 0
            self._history.clear()

class WorkerThread(threading.Thread):
    """工作线程类"""

    def __init__(self, counter, operations, thread_id):
        super().__init__()
        self.counter = counter
        self.operations = operations
        self.thread_id = thread_id
        self.results = []

    def run(self):
        """执行工作线程任务"""
        print(f"线程 {self.thread_id} 开始执行 {len(self.operations)} 个操作")

        for op_type, delay in self.operations:
            time.sleep(delay)  # 模拟工作间隔

            if op_type == 'increment':
                result = self.counter.increment()
            elif op_type == 'decrement':
                result = self.counter.decrement()
            else:
                continue

            self.results.append(result)
            print(f"线程 {self.thread_id}: {op_type} -> {result}")

        print(f"线程 {self.thread_id} 完成所有操作")

def main():
    """主函数：演示线程安全计数器"""
    print("=== 线程安全计数器演示 ===")

    # 创建线程安全计数器
    counter = ThreadSafeCounter()

    # 定义多个工作线程的操作
    thread_operations = {
        1: [('increment', 0.1), ('increment', 0.2), ('decrement', 0.1)],
        2: [('increment', 0.15), ('increment', 0.1), ('increment', 0.2)],
        3: [('decrement', 0.1), ('increment', 0.2), ('decrement', 0.15)],
        4: [('increment', 0.1), ('increment', 0.1), ('increment', 0.1)],
    }

    print(f"初始计数器值: {counter.get_value()}")
    print(f"启动 {len(thread_operations)} 个工作线程...\n")

    # 创建并启动工作线程
    threads = []
    for thread_id, operations in thread_operations.items():
        thread = WorkerThread(counter, operations, thread_id)
        threads.append(thread)
        thread.start()

    # 等待所有线程完成
    for thread in threads:
        thread.join()

    # 显示结果
    final_value = counter.get_value()
    history = counter.get_history()

    print(f"\n=== 执行结果 ===")
    print(f"最终计数器值: {final_value}")
    print(f"总操作数: {len(history)}")

    # 按线程统计操作
    thread_stats = defaultdict(int)
    for record in history:
        thread_stats[record['thread']] += 1

    print(f"各线程操作数:")
    for thread_id, count in thread_stats.items():
        print(f"  线程 {thread_id}: {count} 次操作")

    # 验证结果一致性
    expected_value = sum(1 if op == 'increment' else -1
                         for ops in thread_operations.values()
                         for op, _ in ops)

    print(f"\n=== 一致性验证 ===")
    print(f"期望值: {expected_value}")
    print(f"实际值: {final_value}")
    print(f"结果正确: {'✓' if expected_value == final_value else '✗'}")

    print("\n=== 关键概念 ===")
    print("1. 线程安全类 - 封装共享资源和同步机制")
    print("2. 细粒度锁 - 保护最小临界区")
    print("3. 操作历史 - 跟踪所有线程操作")
    print("4. 结果验证 - 确保多线程执行的正确性")

if __name__ == "__main__":
    main()