#!/usr/bin/env python3
"""
05_race_condition_demo.py
竞态条件演示

这个程序演示了多线程中的竞态条件问题，
以及如何通过锁机制来解决线程安全问题。
"""

import threading
import time

# 共享资源
counter = 0

def increment_counter():
    """递增计数器（存在竞态条件）"""
    global counter

    # 读取-修改-写入 操作不是原子的
    temp = counter          # 步骤1：读取
    time.sleep(0.001)      # 模拟处理时间
    temp += 1             # 步骤2：修改
    counter = temp        # 步骤3：写入

    print(f"线程 {threading.current_thread().ident}: Counter 现在是: {counter}")

def test_race_condition():
    """测试竞态条件"""
    global counter
    counter = 0

    print("=== 竞态条件测试 ===")
    print(f"初始 counter 值: {counter}")

    # 创建多个线程同时修改counter
    threads = []
    for i in range(5):
        thread = threading.Thread(target=increment_counter)
        threads.append(thread)
        thread.start()

    # 等待所有线程完成
    for thread in threads:
        thread.join()

    print(f"最终 counter 值: {counter} (期望值: 5)")
    print("问题：由于竞态条件，最终结果可能不是期望的5！\n")

# 使用锁的版本
counter_safe = 0
counter_lock = threading.Lock()

def safe_increment_counter():
    """线程安全的计数器递增"""
    global counter_safe

    # 使用锁保护关键代码段
    with counter_lock:  # 自动获取和释放锁
        temp = counter_safe
        time.sleep(0.001)  # 即使有延迟，其他线程也无法进入
        temp += 1
        counter_safe = temp

        print(f"线程 {threading.current_thread().ident}: Safe Counter 现在是: {counter_safe}")

def test_thread_safety():
    """测试线程安全性"""
    global counter_safe
    counter_safe = 0

    print("=== 线程安全测试 ===")
    print(f"初始 safe counter 值: {counter_safe}")

    threads = []
    for i in range(5):
        thread = threading.Thread(target=safe_increment_counter)
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    print(f"最终 safe counter 值: {counter_safe} (期望值: 5)")
    print("成功：使用锁确保了线程安全！")

def main():
    """主函数：对比竞态条件和线程安全"""
    print("=== 竞态条件与线程安全演示 ===")
    print("主线程ID:", threading.current_thread().ident)

    # 测试竞态条件
    test_race_condition()

    # 测试线程安全
    test_thread_safety()

    print("\n=== 关键概念 ===")
    print("1. 竞态条件 - 多线程同时访问共享资源导致的不确定结果")
    print("2. 原子操作 - 不可分割的操作")
    print("3. 锁机制 - 保护共享资源的访问")
    print("4. with语句 - 自动获取和释放锁")
    print("5. 线程安全 - 确保多线程环境下的正确性")

    print("\n=== 解决方案 ===")
    print("1. 使用 threading.Lock() 保护共享资源")
    print("2. 使用 with 语句确保锁的正确释放")
    print("3. 避免在锁内执行耗时操作")
    print("4. 考虑使用队列等其他同步机制")

if __name__ == "__main__":
    main()