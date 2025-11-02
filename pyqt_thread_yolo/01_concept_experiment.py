#!/usr/bin/env python3
"""
01_concept_experiment.py
概念对比实验：单线程 vs 多线程

这个程序演示了单线程和多线程执行的区别，
帮助理解多线程的基本概念和性能优势。
"""

import time
import threading

def task(name, duration):
    """模拟一个耗时任务"""
    print(f"开始执行任务: {name}")
    time.sleep(duration)
    print(f"任务完成: {name}")

def main():
    """主函数：对比单线程和多线程执行"""
    print("=== 概念对比实验 ===")
    print("这个程序将演示单线程和多线程的执行差异\n")

    # 单线程执行
    print("=== 单线程执行 ===")
    start_time = time.time()
    task("任务A", 2)
    task("任务B", 3)
    single_thread_time = time.time() - start_time
    print(f"单线程总耗时: {single_thread_time:.2f}秒\n")

    # 多线程执行
    print("=== 多线程执行 ===")
    start_time = time.time()
    thread1 = threading.Thread(target=task, args=("任务A", 2))
    thread2 = threading.Thread(target=task, args=("任务B", 3))

    thread1.start()
    thread2.start()

    thread1.join()
    thread2.join()
    multi_thread_time = time.time() - start_time
    print(f"多线程总耗时: {multi_thread_time:.2f}秒\n")

    # 计算效率提升
    efficiency = ((single_thread_time - multi_thread_time) / single_thread_time * 100)
    print(f"效率提升: {efficiency:.1f}%")

    print("\n=== 结论 ===")
    print("多线程可以显著提高执行效率，特别是对于独立的耗时任务。")
    print("注意：实际提升效果取决于任务类型和系统资源。")

if __name__ == "__main__":
    main()