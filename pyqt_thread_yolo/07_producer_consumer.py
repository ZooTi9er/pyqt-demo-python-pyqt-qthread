#!/usr/bin/env python3
"""
07_producer_consumer.py
生产者-消费者模式

这个程序演示了经典的生产者-消费者模式，
使用队列作为线程间的缓冲区。
"""

import threading
import time
import queue
import random
from collections import defaultdict

class Producer(threading.Thread):
    """生产者线程"""

    def __init__(self, name, buffer, items):
        super().__init__(name=name)
        self.buffer = buffer
        self.items = items
        self.produced = 0

    def run(self):
        """生产者运行逻辑"""
        print(f"生产者 {self.name} 开始生产")

        for i, item in enumerate(self.items):
            try:
                print(f"生产者 {self.name} 尝试生产: {item}")

                # 尝试将物品放入缓冲区
                self.buffer.put(item, timeout=1)  # 如果队列满，等待1秒
                print(f"生产者 {self.name} 成功生产: {item}")
                self.produced += 1

            except queue.Full:
                print(f"生产者 {self.name} 等待消费者消费...")
                self.buffer.put(item)  # 阻塞等待
                print(f"生产者 {self.name} 成功生产: {item}")
                self.produced += 1

            # 模拟生产时间
            time.sleep(random.uniform(0.1, 0.5))

        print(f"生产者 {self.name} 完成生产，共生产 {self.produced} 个物品")

class Consumer(threading.Thread):
    """消费者线程"""

    def __init__(self, name, buffer, consume_count):
        super().__init__(name=name)
        self.buffer = buffer
        self.consume_count = consume_count
        self.consumed = 0

    def run(self):
        """消费者运行逻辑"""
        print(f"消费者 {self.name} 开始消费")

        while self.consumed < self.consume_count:
            try:
                # 尝试从缓冲区取出物品
                item = self.buffer.get(timeout=2)  # 如果队列空，等待2秒
                print(f"消费者 {self.name} 消费: {item}")

                # 模拟处理时间
                time.sleep(random.uniform(0.2, 0.8))

                # 通知队列任务完成
                self.buffer.task_done()
                self.consumed += 1

            except queue.Empty:
                print(f"消费者 {self.name} 等待生产...")
                if self.buffer.empty():  # 检查是否真的没有数据了
                    break

        print(f"消费者 {self.name} 完成消费，共消费 {self.consumed} 项")

class BufferMonitor(threading.Thread):
    """缓冲区监控器"""

    def __init__(self, buffer):
        super().__init__(name="BufferMonitor", daemon=True)
        self.buffer = buffer
        self.running = True

    def run(self):
        """监控缓冲区状态"""
        while self.running:
            size = self.buffer.qsize()
            print(f"[监控] 缓冲区大小: {size}/{self.buffer.maxsize}")
            time.sleep(1)

    def stop(self):
        """停止监控"""
        self.running = False

def main():
    """主函数：启动生产者和消费者"""
    print("=== 生产者-消费者模式演示 ===")

    # 使用线程安全的队列作为缓冲区
    buffer_size = 5
    buffer = queue.Queue(maxsize=buffer_size)

    # 生产数据
    products = [f"产品-{i}" for i in range(10)]

    print(f"缓冲区大小: {buffer_size}")
    print(f"待生产产品: {len(products)} 个")
    print(f"产品列表: {products}\n")

    # 创建监控器
    monitor = BufferMonitor(buffer)
    monitor.start()

    # 创建生产者和消费者线程
    producer_thread = Producer("生产者A", buffer, products)
    consumer_thread = Consumer("消费者B", buffer, len(products))

    # 启动消费者（先启动，等待数据）
    consumer_thread.start()
    time.sleep(0.5)  # 确保消费者先运行

    # 启动生产者
    producer_thread.start()

    # 等待完成
    producer_thread.join()
    consumer_thread.join()

    # 停止监控
    monitor.stop()

    print("\n=== 执行统计 ===")
    print(f"生产者生产数量: {producer_thread.produced}")
    print(f"消费者消费数量: {consumer_thread.consumed}")
    print(f"缓冲区剩余大小: {buffer.qsize()}")

    # 检查是否有剩余物品
    remaining_items = []
    while not buffer.empty():
        remaining_items.append(buffer.get())

    if remaining_items:
        print(f"剩余物品: {remaining_items}")
    else:
        print("所有物品已被消费完毕")

    print("\n=== 关键概念 ===")
    print("1. 生产者-消费者模式 - 解耦数据生产和消费")
    print("2. 缓冲区 - 使用队列作为线程间数据缓冲")
    print("3. 阻塞操作 - put()和get()的阻塞行为")
    print("4. 超时机制 - 避免无限等待")
    print("5. 任务完成通知 - task_done()和join()机制")

    print("\n=== 优势 ===")
    print("1. 解耦生产者和消费者的执行速度")
    print("2. 提高系统并发性能")
    print("3. 平衡负载，避免资源浪费")
    print("4. 易于扩展和维护")

if __name__ == "__main__":
    main()