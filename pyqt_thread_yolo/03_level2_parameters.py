#!/usr/bin/env python3
"""
03_level2_parameters.py
带参数的线程

这个程序演示了如何创建带参数的工作线程，
以及如何管理多个线程的执行。
"""

import threading
import time

def worker_task(name, duration):
    """工作线程任务：带参数"""
    print(f"工作线程 {name} 开始执行 (线程ID: {threading.current_thread().ident})")
    time.sleep(duration)
    print(f"工作线程 {name} 完成任务（耗时 {duration} 秒）")

def main():
    """主函数：演示多线程任务管理"""
    print("=== 带参数的多线程演示 ===")
    print("主线程ID:", threading.current_thread().ident)

    # 创建多个工作线程
    threads = []
    tasks = [
        ("文件下载", 2),
        ("数据处理", 3),
        ("网络请求", 1)
    ]

    print("\n1. 创建并启动多个工作线程...")
    for name, duration in tasks:
        thread = threading.Thread(target=worker_task, args=(name, duration))
        threads.append(thread)
        thread.start()
        print(f"启动线程: {name}")

    print(f"\n2. 主线程继续执行，共有 {len(threads)} 个工作线程在运行...")

    # 等待所有线程完成
    print("3. 等待所有工作线程完成...")
    for i, thread in enumerate(threads):
        thread.join()
        print(f"线程 {i+1} 已回收")

    print("\n4. 所有任务完成！")

    # 线程统计
    active_count = threading.active_count()
    print(f"当前活跃线程数: {active_count}")

    print("\n=== 关键概念 ===")
    print("1. args参数 - 向线程函数传递参数")
    print("2. 线程管理 - 同时管理多个线程")
    print("3. join() - 确保所有线程完成")
    print("4. active_count() - 获取活跃线程数")

if __name__ == "__main__":
    main()