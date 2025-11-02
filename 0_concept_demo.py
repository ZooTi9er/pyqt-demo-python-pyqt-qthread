#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第零章示例 1：线程基础概念演示
生活化比喻：单车道 vs 多车道高速公路

这个演示通过生活中的例子来解释线程的基本概念，帮助零基础学习者理解：
1. 什么是单线程（串行执行）
2. 什么是多线程（并发执行）
3. 为什么需要多线程（性能提升）
4. 多线程的适用场景

运行这个示例：
python 0_concept_demo.py
"""

import time
import threading
from datetime import datetime

class ThreadConceptDemo:
    """线程概念演示类"""

    def __init__(self):
        print("🎓 第零章：线程基础概念演示")
        print("=" * 50)
        print("生活化比喻：单车道 vs 多车道高速公路")
        print("=" * 50)

    def single_lane_highway(self):
        """单车道高速公路（单线程比喻）"""
        print("\n🚗 单车道高速公路演示（单线程）")
        print("-" * 30)

        start_time = time.time()

        # 模拟汽车通过单车道
        cars = ["小汽车A", "小汽车B", "大卡车C", "公交车D", "摩托车E"]

        for i, car in enumerate(cars, 1):
            print(f"第{i}辆车 ({car}) 正在通过收费站...")
            # 模拟每辆车通过收费站需要的时间
            if "大卡车" in car:
                time.sleep(3)  # 大卡车通过慢
            elif "公交车" in car:
                time.sleep(2)  # 公交车通过中等速度
            else:
                time.sleep(1)  # 小汽车通过快

            print(f"   {car} 已通过收费站")

        total_time = time.time() - start_time
        print(f"📊 单车道总耗时: {total_time:.1f} 秒")
        print("💡 特点：所有车辆必须排队等待，一辆接一辆通过")
        return total_time

    def multi_lane_highway(self):
        """多车道高速公路（多线程比喻）"""
        print("\n🛣️ 多车道高速公路演示（多线程）")
        print("-" * 30)

        start_time = time.time()

        # 定义车辆通过收费站的函数
        def pass_toll_booth(car_name, processing_time):
            print(f"{car_name} 正在通过收费站...")
            time.sleep(processing_time)
            print(f"   {car_name} 已通过收费站")

        # 车辆信息
        cars_info = [
            ("小汽车A", 1),
            ("小汽车B", 1),
            ("大卡车C", 3),
            ("公交车D", 2),
            ("摩托车E", 1)
        ]

        # 创建多个线程（模拟多个车道）
        threads = []
        for car_name, processing_time in cars_info:
            thread = threading.Thread(
                target=pass_toll_booth,
                args=(car_name, processing_time),
                name=f"车道-{car_name}"
            )
            threads.append(thread)
            thread.start()  # 同时启动（车辆同时进入不同车道）

        # 等待所有车辆通过
        for thread in threads:
            thread.join()

        total_time = time.time() - start_time
        print(f"📊 多车道总耗时: {total_time:.1f} 秒")
        print("💡 特点：多辆车可以同时通过，大大提高通行效率")
        return total_time

    def kitchen_cooking_single_thread(self):
        """厨房做菜：单线程方式"""
        print("\n🍳 厨房做菜演示 - 单线程方式")
        print("-" * 30)

        start_time = time.time()

        # 做菜步骤
        tasks = [
            ("洗米", 1),
            ("煮饭", 5),
            ("洗菜", 2),
            ("切菜", 1),
            ("炒菜", 3),
            ("烧汤", 4)
        ]

        print("开始做菜...")
        for task, duration in tasks:
            print(f"正在执行: {task} (需要 {duration} 分钟)")
            time.sleep(duration)
            print(f"   完成: {task}")

        total_time = time.time() - start_time
        print(f"📊 单线程做菜总耗时: {total_time:.1f} 分钟")
        print("💡 特点：必须一步一步来，不能同时进行多项任务")
        return total_time

    def kitchen_cooking_multi_thread(self):
        """厨房做菜：多线程方式"""
        print("\n🍳 厨房做菜演示 - 多线程方式")
        print("-" * 30)

        start_time = time.time()

        # 定义做菜任务
        def cook_task(task_name, duration):
            print(f"开始: {task_name} (需要 {duration} 分钟)")
            time.sleep(duration)
            print(f"   完成: {task_name}")

        # 可以并行执行的任务组
        task_groups = [
            [("洗米", 1), ("洗菜", 2)],  # 可以同时准备食材
            [("煮饭", 5)],              # 饭需要独立时间
            [("切菜", 1)],              # 切菜需要时间
            [("炒菜", 3), ("烧汤", 4)]  # 可以同时烹饪
        ]

        print("开始做菜（多线程并行处理）...")

        # 按组执行（模拟依赖关系）
        threads = []
        for group in task_groups:
            group_threads = []
            for task_name, duration in group:
                thread = threading.Thread(
                    target=cook_task,
                    args=(task_name, duration),
                    name=f"任务-{task_name}"
                )
                group_threads.append(thread)
                thread.start()
                threads.append(thread)

            # 等待当前组完成再进行下一组
            for thread in group_threads:
                thread.join()

        total_time = time.time() - start_time
        print(f"📊 多线程做菜总耗时: {total_time:.1f} 分钟")
        print("💡 特点：多项任务可以同时进行，大大提高效率")
        return total_time

    def io_vs_cpu_bound_demo(self):
        """I/O密集型 vs CPU密集型任务演示"""
        print("\n⚡ 任务类型演示：I/O密集型 vs CPU密集型")
        print("-" * 30)

        # I/O密集型任务（模拟下载文件）
        def download_file(filename, size_mb):
            print(f"开始下载: {filename} ({size_mb}MB)")
            # I/O操作：模拟网络下载等待
            time.sleep(size_mb * 0.1)  # 每MB需要0.1秒
            print(f"   下载完成: {filename}")
            return f"{filename} 下载完成"

        # CPU密集型任务（模拟数据处理）
        def process_data(data_size):
            print(f"开始处理数据: {data_size} 条记录")
            # CPU操作：模拟计算密集型任务
            result = sum(i * i for i in range(data_size))
            print(f"   数据处理完成: {data_size} 条记录")
            return result

        files = [
            ("文件A.pdf", 10),
            ("文件B.jpg", 15),
            ("文件C.mp4", 20)
        ]

        data_sizes = [10000, 15000, 20000]

        print("\n📥 I/O密集型任务测试（文件下载）")

        # 单线程下载
        start_time = time.time()
        for filename, size in files:
            download_file(filename, size)
        single_io_time = time.time() - start_time
        print(f"单线程下载耗时: {single_io_time:.2f} 秒")

        # 多线程下载
        start_time = time.time()
        threads = []
        for filename, size in files:
            thread = threading.Thread(target=download_file, args=(filename, size))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        multi_io_time = time.time() - start_time
        print(f"多线程下载耗时: {multi_io_time:.2f} 秒")
        print(f"I/O任务加速比: {single_io_time/multi_io_time:.2f}x")

        print("\n🧮 CPU密集型任务测试（数据处理）")

        # 单线程处理
        start_time = time.time()
        for size in data_sizes:
            process_data(size)
        single_cpu_time = time.time() - start_time
        print(f"单线程处理耗时: {single_cpu_time:.2f} 秒")

        # 多线程处理
        start_time = time.time()
        threads = []
        for size in data_sizes:
            thread = threading.Thread(target=process_data, args=(size,))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        multi_cpu_time = time.time() - start_time
        print(f"多线程处理耗时: {multi_cpu_time:.2f} 秒")
        print(f"CPU任务加速比: {single_cpu_time/multi_cpu_time:.2f}x")

        print("\n💡 关键结论:")
        print("- I/O密集型任务：多线程效果显著（加速比高）")
        print("- CPU密集型任务：多线程效果有限（受GIL限制）")
        print("- 这就是为什么GUI应用特别适合多线程（大量I/O操作）")

    def demonstrate_key_concepts(self):
        """演示线程关键概念"""
        print("\n🎯 线程关键概念演示")
        print("-" * 30)

        # 演示线程创建和执行
        def worker_function(worker_id, duration):
            """工作线程函数"""
            print(f"工作线程 {worker_id} 开始执行")
            start = time.time()
            time.sleep(duration)
            end = time.time()
            print(f"工作线程 {worker_id} 执行完成 (耗时: {end-start:.1f}秒)")
            return f"线程{worker_id}结果"

        print("创建和启动多个工作线程...")

        # 创建多个线程
        workers = [
            ("工人A", 2),
            ("工人B", 1.5),
            ("工人C", 2.5),
            ("工人D", 1)
        ]

        threads = []
        results = {}

        for worker_id, duration in workers:
            thread = threading.Thread(
                target=lambda wid=worker_id, dur=duration: results.update({wid: worker_function(wid, dur)}),
                name=f"Worker-{worker_id}"
            )
            threads.append(thread)
            print(f"   创建线程: {thread.name}")

        print("启动所有线程...")
        start_time = time.time()

        # 启动所有线程
        for thread in threads:
            thread.start()
            print(f"   启动线程: {thread.name}")

        # 主线程继续工作
        print("主线程继续执行其他任务...")
        time.sleep(0.5)
        print("主线程任务完成")

        # 等待所有工作线程完成
        print("等待所有工作线程完成...")
        for thread in threads:
            thread.join()

        total_time = time.time() - start_time
        print(f"\n📊 多线程执行总耗时: {total_time:.1f} 秒")
        print("工作线程结果:")
        for worker_id, result in results.items():
            print(f"   {worker_id}: {result}")

        print("\n💡 关键概念总结:")
        print("1. 并发执行：多个线程同时运行")
        print("2. 资源共享：线程共享进程的内存和资源")
        print("3. 独立执行：每个线程有独立的执行路径")
        print("4. 同步协调：需要机制协调线程间的执行")

    def run_all_demos(self):
        """运行所有演示"""
        print(f"\n🕒 演示开始时间: {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 60)

        # 1. 高速公路比喻
        single_time = self.single_lane_highway()
        multi_time = self.multi_lane_highway()
        highway_speedup = single_time / multi_time
        print(f"\n🚀 高速公路演示加速比: {highway_speedup:.2f}x")

        # 2. 厨房做菜比喻
        single_cook_time = self.kitchen_cooking_single_thread()
        multi_cook_time = self.kitchen_cooking_multi_thread()
        cooking_speedup = single_cook_time / multi_cook_time
        print(f"\n🍳 厨房演示加速比: {cooking_speedup:.2f}x")

        # 3. 任务类型对比
        self.io_vs_cpu_bound_demo()

        # 4. 关键概念演示
        self.demonstrate_key_concepts()

        print("\n" + "=" * 60)
        print("🎉 所有演示完成！")
        print("\n📚 学习要点总结:")
        print("1. 单线程：按顺序执行，一次只做一件事")
        print("2. 多线程：同时执行多件事，提高效率")
        print("3. 适用场景：I/O密集型任务效果最好")
        print("4. GUI应用：特别适合多线程，避免界面冻结")
        print("5. 下一步：学习 Python threading 的具体用法")

        print(f"\n🕒 演示结束时间: {datetime.now().strftime('%H:%M:%S')}")

def main():
    """主函数"""
    print("🚀 启动线程基础概念演示程序")
    print("这个程序将通过生活化的比喻帮助你理解线程概念")
    print()

    # 创建演示实例
    demo = ThreadConceptDemo()

    try:
        # 运行所有演示
        demo.run_all_demos()

        print("\n" + "=" * 60)
        print("✅ 程序执行完成！")
        print("\n下一步建议:")
        print("1. 运行 1_threading_basics.py 学习 Python threading 基础")
        print("2. 运行 2_threading_vs_qthread.py 理解 threading 和 QThread 的差异")
        print("3. 阅读教学文档的第零章内容")

    except KeyboardInterrupt:
        print("\n\n⏹️ 程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()