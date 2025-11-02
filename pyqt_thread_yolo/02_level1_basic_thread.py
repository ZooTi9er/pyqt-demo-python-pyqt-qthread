#!/usr/bin/env python3
"""
02_level1_basic_thread.py
基础线程创建

这个程序演示了最基本的线程创建和管理，
是学习多线程编程的第一步。
"""

import threading
import time

def simple_task():
    """简单任务：打印问候语"""
    print("Hello from thread!")
    time.sleep(1)
    print("Thread finished!")

def main():
    """主函数：演示基本的线程操作"""
    print("=== 基础线程创建演示 ===")
    print("主线程ID:", threading.current_thread().ident)

    # 创建线程
    print("\n1. 创建线程...")
    thread = threading.Thread(target=simple_task)
    print(f"新线程ID: {thread.ident}")

    # 启动线程
    print("2. 启动线程...")
    thread.start()
    print("主线程继续执行...")

    # 等待线程完成
    print("3. 等待线程完成...")
    thread.join()

    print("4. 所有任务完成！")
    print(f"线程状态: {'运行中' if thread.is_alive() else '已结束'}")

    print("\n=== 关键概念 ===")
    print("1. threading.Thread() - 创建线程对象")
    print("2. start() - 启动线程")
    print("3. join() - 等待线程结束")
    print("4. is_alive() - 检查线程状态")

if __name__ == "__main__":
    main()