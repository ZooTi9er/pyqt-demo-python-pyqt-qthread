#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第零章示例 2：Python threading 基础
第一个多线程程序的完整教学

这个示例将教你：
1. Python threading 模块的基本用法
2. 如何创建和启动线程
3. 如何等待线程完成
4. 线程的生命周期管理
5. 常见的线程问题和解决方法

运行这个示例：
python 1_threading_basics.py
"""

import threading
import time
import random
from datetime import datetime
from queue import Queue
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(threadName)s] %(message)s',
    datefmt='%H:%M:%S'
)

class ThreadingBasicsDemo:
    """Python threading 基础演示类"""

    def __init__(self):
        print("🎓 第零章示例 2：Python threading 基础")
        print("=" * 50)
        print("学习 Python 原生 threading 模块的基本用法")
        print("=" * 50)

    def example_1_basic_thread_creation(self):
        """示例1：最基础的线程创建和启动"""
        print("\n📝 示例1：基础线程创建")
        print("-" * 30)

        def simple_worker(worker_name):
            """简单的工作函数"""
            print(f"工作线程 {worker_name} 开始执行")
            time.sleep(2)  # 模拟工作
            print(f"工作线程 {worker_name} 执行完成")

        print("创建多个工作线程...")

        # 方法1：创建线程但不立即启动
        thread1 = threading.Thread(target=simple_worker, args=("线程A",))
        thread2 = threading.Thread(target=simple_worker, args=("线程B",))
        thread3 = threading.Thread(target=simple_worker, args=("线程C",))

        print("启动所有线程...")
        thread1.start()
        thread2.start()
        thread3.start()

        print("等待所有线程完成...")
        thread1.join()
        thread2.join()
        thread3.join()

        print("所有线程执行完成！")

    def example_2_thread_with_return_value(self):
        """示例2：如何获取线程的返回值"""
        print("\n📝 示例2：获取线程返回值")
        print("-" * 30)

        def calculate_worker(task_name, numbers):
            """计算工作线程"""
            print(f"{task_name} 开始计算")
            result = sum(numbers)
            time.sleep(1)  # 模拟计算时间
            print(f"{task_name} 计算完成，结果: {result}")
            return result

        # 使用字典来存储结果
        results = {}
        def wrapper(task_name, numbers):
            """包装函数，用于存储结果"""
            results[task_name] = calculate_worker(task_name, numbers)

        # 创建任务
        tasks = [
            ("任务A", [1, 2, 3, 4, 5]),
            ("任务B", [10, 20, 30, 40, 50]),
            ("任务C", [100, 200, 300, 400, 500])
        ]

        threads = []
        for task_name, numbers in tasks:
            thread = threading.Thread(
                target=wrapper,
                args=(task_name, numbers),
                name=f"Calculator-{task_name}"
            )
            threads.append(thread)
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        print("\n计算结果汇总:")
        for task_name, result in results.items():
            print(f"  {task_name}: {result}")

    def example_3_thread_class_inheritance(self):
        """示例3：通过继承 Thread 类创建线程"""
        print("\n📝 示例3：继承 Thread 类")
        print("-" * 30)

        class WorkerThread(threading.Thread):
            """工作线程类"""
            def __init__(self, worker_name, task_duration):
                super().__init__(name=f"Worker-{worker_name}")
                self.worker_name = worker_name
                self.task_duration = task_duration
                self.result = None

            def run(self):
                """重写 run 方法"""
                print(f"{self.worker_name} 开始执行任务")
                start_time = time.time()

                # 模拟工作
                time.sleep(self.task_duration)

                end_time = time.time()
                self.result = f"{self.worker_name} 完成任务 (耗时: {end_time-start_time:.1f}秒)"
                print(self.result)

        # 创建工作线程实例
        workers = [
            WorkerThread("工作A", 1.5),
            WorkerThread("工作B", 2.0),
            WorkerThread("工作C", 1.0)
        ]

        print("启动工作线程...")
        for worker in workers:
            worker.start()

        print("等待工作线程完成...")
        for worker in workers:
            worker.join()

        print("\n所有工作线程结果:")
        for worker in workers:
            print(f"  {worker.result}")

    def example_4_thread_synchronization(self):
        """示例4：线程同步基础"""
        print("\n📝 示例4：线程同步")
        print("-" * 30)

        # 创建一个共享资源
        class SharedCounter:
            def __init__(self):
                self.count = 0
                self.lock = threading.Lock()

            def increment(self, thread_name):
                """线程安全的计数增加"""
                with self.lock:  # 获取锁
                    current_count = self.count
                    time.sleep(0.01)  # 模拟处理时间
                    self.count = current_count + 1
                    print(f"{thread_name}: {current_count} -> {self.count}")

        counter = SharedCounter()

        def worker_thread(thread_name, increments):
            """工作线程"""
            for i in range(increments):
                counter.increment(f"{thread_name}-{i}")

        print("启动多个线程操作共享计数器...")
        threads = []
        for i in range(3):
            thread = threading.Thread(
                target=worker_thread,
                args=(f"线程{i+1}", 5),
                name=f"CounterWorker-{i+1}"
            )
            threads.append(thread)
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        print(f"\n最终计数器值: {counter.count} (期望值: 15)")

    def example_5_thread_communication(self):
        """示例5：线程间通信"""
        print("\n📝 示例5：线程间通信")
        print("-" * 30)

        # 生产者-消费者模式
        def producer(queue, producer_name, item_count):
            """生产者线程"""
            print(f"{producer_name} 开始生产 {item_count} 个物品")
            for i in range(item_count):
                item = f"{producer_name}-物品{i+1}"
                queue.put(item)
                print(f"{producer_name} 生产了: {item}")
                time.sleep(random.uniform(0.1, 0.5))
            print(f"{producer_name} 生产完成")

        def consumer(queue, consumer_name):
            """消费者线程"""
            consumed_count = 0
            while True:
                try:
                    # 设置超时，避免无限等待
                    item = queue.get(timeout=2)
                    print(f"{consumer_name} 消费了: {item}")
                    consumed_count += 1
                    queue.task_done()
                    time.sleep(random.uniform(0.2, 0.6))
                except:
                    # 超时，表示没有更多物品
                    break
            print(f"{consumer_name} 消费完成，总共消费了 {consumed_count} 个物品")

        # 创建通信队列
        communication_queue = Queue(maxsize=10)

        # 创建生产者线程
        producers = [
            threading.Thread(target=producer, args=(communication_queue, "生产者A", 5)),
            threading.Thread(target=producer, args=(communication_queue, "生产者B", 4))
        ]

        # 创建消费者线程
        consumers = [
            threading.Thread(target=consumer, args=(communication_queue, "消费者X")),
            threading.Thread(target=consumer, args=(communication_queue, "消费者Y"))
        ]

        print("启动生产者和消费者线程...")

        # 先启动消费者
        for consumer in consumers:
            consumer.start()

        # 再启动生产者
        for producer in producers:
            producer.start()

        # 等待生产者完成
        for producer in producers:
            producer.join()

        # 等待队列中的所有物品被消费
        communication_queue.join()

        print("生产者-消费者演示完成")

    def example_6_thread_daemon(self):
        """示例6：守护线程"""
        print("\n📝 示例6：守护线程")
        print("-" * 30)

        def background_worker():
            """后台工作线程（守护线程）"""
            while True:
                print("🔧 后台线程正在工作...")
                time.sleep(1)

        def main_task():
            """主任务"""
            print("📋 主任务开始执行")
            time.sleep(3)
            print("📋 主任务执行完成")

        # 创建守护线程
        daemon_thread = threading.Thread(
            target=background_worker,
            name="BackgroundWorker",
            daemon=True  # 设置为守护线程
        )

        print("启动守护线程...")
        daemon_thread.start()

        print("执行主任务...")
        main_task()

        print("主程序即将退出，守护线程会自动结束")

    def example_7_thread_pool_pattern(self):
        """示例7：简单的线程池模式"""
        print("\n📝 示例7：简单线程池模式")
        print("-" * 30)

        class SimpleThreadPool:
            """简单线程池实现"""
            def __init__(self, max_workers):
                self.max_workers = max_workers
                self.task_queue = Queue()
                self.workers = []
                self.running = True

            def worker_function(self):
                """工作线程函数"""
                while self.running:
                    try:
                        # 获取任务，设置超时避免无限阻塞
                        task_func, args, kwargs = self.task_queue.get(timeout=1)
                        try:
                            task_func(*args, **kwargs)
                        finally:
                            self.task_queue.task_done()
                    except:
                        # 超时或其他异常，继续循环
                        continue

            def submit(self, func, *args, **kwargs):
                """提交任务到线程池"""
                self.task_queue.put((func, args, kwargs))

            def start(self):
                """启动线程池"""
                for i in range(self.max_workers):
                    worker = threading.Thread(
                        target=self.worker_function,
                        name=f"PoolWorker-{i+1}",
                        daemon=True
                    )
                    worker.start()
                    self.workers.append(worker)

            def shutdown(self):
                """关闭线程池"""
                self.running = False
                self.task_queue.join()

        # 测试线程池
        def process_task(task_id):
            """处理任务"""
            print(f"开始处理任务 {task_id}")
            time.sleep(random.uniform(0.5, 2.0))
            print(f"任务 {task_id} 处理完成")

        # 创建线程池
        thread_pool = SimpleThreadPool(max_workers=3)
        thread_pool.start()

        print("向线程池提交任务...")
        for i in range(8):
            thread_pool.submit(process_task, f"Task-{i+1}")

        print("等待所有任务完成...")
        thread_pool.shutdown()

        print("线程池演示完成")

    def example_8_common_problems(self):
        """示例8：常见问题和解决方案"""
        print("\n📝 示例8：常见线程问题")
        print("-" * 30)

        # 问题1：竞态条件
        print("\n❌ 问题1：竞态条件演示")
        class UnsafeCounter:
            def __init__(self):
                self.count = 0

            def increment(self):
                """非线程安全的计数增加"""
                current = self.count
                time.sleep(0.001)  # 模拟处理时间
                self.count = current + 1

        # 创建非线程安全计数器
        unsafe_counter = UnsafeCounter()

        def unsafe_worker():
            for _ in range(100):
                unsafe_counter.increment()

        # 启动多个线程
        threads = []
        for i in range(10):
            thread = threading.Thread(target=unsafe_worker)
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        print(f"非线程安全计数器结果: {unsafe_counter.count} (期望值: 1000)")

        # 解决方案：使用锁
        print("\n✅ 解决方案：使用线程锁")
        class SafeCounter:
            def __init__(self):
                self.count = 0
                self.lock = threading.Lock()

            def increment(self):
                """线程安全的计数增加"""
                with self.lock:
                    current = self.count
                    time.sleep(0.001)  # 模拟处理时间
                    self.count = current + 1

        safe_counter = SafeCounter()

        def safe_worker():
            for _ in range(100):
                safe_counter.increment()

        # 启动多个线程
        threads = []
        for i in range(10):
            thread = threading.Thread(target=safe_worker)
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        print(f"线程安全计数器结果: {safe_counter.count} (期望值: 1000)")

        # 问题2：死锁演示（简化版）
        print("\n⚠️ 死锁风险演示")
        def demonstrate_deadlock_risk():
            lock1 = threading.Lock()
            lock2 = threading.Lock()

            def worker1():
                with lock1:
                    print("工作线程1 获得锁1")
                    time.sleep(0.1)
                    print("工作线程1 尝试获得锁2...")
                    with lock2:
                        print("工作线程1 获得两个锁")

            def worker2():
                with lock2:
                    print("工作线程2 获得锁2")
                    time.sleep(0.1)
                    print("工作线程2 尝试获得锁1...")
                    with lock1:
                        print("工作线程2 获得两个锁")

            # 启动线程（可能会死锁）
            thread1 = threading.Thread(target=worker1, daemon=True)
            thread2 = threading.Thread(target=worker2, daemon=True)

            thread1.start()
            thread2.start()

            # 设置超时，避免真的死锁
            thread1.join(timeout=2)
            thread2.join(timeout=2)

        print("演示死锁风险（2秒超时保护）...")
        demonstrate_deadlock_risk()
        print("死锁风险演示完成")

    def run_all_examples(self):
        """运行所有示例"""
        print(f"\n🕒 演示开始时间: {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 60)

        try:
            # 运行所有示例
            self.example_1_basic_thread_creation()
            self.example_2_thread_with_return_value()
            self.example_3_thread_class_inheritance()
            self.example_4_thread_synchronization()
            self.example_5_thread_communication()
            self.example_6_thread_daemon()
            self.example_7_thread_pool_pattern()
            self.example_8_common_problems()

            print("\n" + "=" * 60)
            print("🎉 所有 threading 基础示例完成！")
            print("\n📚 学习要点总结:")
            print("1. 线程创建：threading.Thread(target=func, args=(...))")
            print("2. 线程启动：thread.start()")
            print("3. 线程等待：thread.join()")
            print("4. 线程安全：使用 threading.Lock() 保护共享资源")
            print("5. 线程通信：使用 queue.Queue 进行线程间通信")
            print("6. 守护线程：设置 daemon=True，主线程退出时自动结束")
            print("7. 线程池：复用线程，提高效率")
            print("8. 常见问题：竞态条件、死锁等需要特别注意")

        except Exception as e:
            print(f"\n❌ 示例执行出错: {e}")
            import traceback
            traceback.print_exc()

def main():
    """主函数"""
    print("🚀 启动 Python threading 基础演示程序")
    print("这个程序将教你 Python threading 模块的基本用法")
    print()

    # 创建演示实例
    demo = ThreadingBasicsDemo()

    try:
        # 运行所有示例
        demo.run_all_examples()

        print("\n" + "=" * 60)
        print("✅ 程序执行完成！")
        print("\n下一步建议:")
        print("1. 运行 2_threading_vs_qthread.py 理解 threading 和 QThread 的差异")
        print("2. 学习如何从 threading 平滑迁移到 PyQt QThread")
        print("3. 阅读教学文档的相关章节")

    except KeyboardInterrupt:
        print("\n\n⏹️ 程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()