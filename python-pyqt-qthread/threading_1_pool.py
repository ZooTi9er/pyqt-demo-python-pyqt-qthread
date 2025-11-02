import concurrent.futures
import time
import requests

# 创建一个包含6个数字的列表，用于循环请求
words = list(range(6))

def request_wiki_page(word):
    """
    请求维基百科页面的函数

    这个函数设计为与 ThreadPoolExecutor 兼容的形式：
    - 接收单个参数
    - 返回结果或抛出异常
    - 无副作用，适合并发执行

    Args:
        word (int): 要查询的数字

    Returns:
        tuple: (word, success, response_time) - 查询结果

    Raises:
        requests.exceptions.RequestException: 网络请求异常
    """
    start_time = time.time()
    try:
        # 向维基百科发送一个GET请求
        response = requests.get(f"https://en.wikipedia.org/wiki/{word}")
        response_time = time.time() - start_time

        print(f"线程池工作者 成功请求: {word} (耗时: {response_time:.3f}s)")
        return (word, True, response_time)

    except requests.exceptions.RequestException as e:
        response_time = time.time() - start_time
        print(f"请求失败: {word} - {e} (耗时: {response_time:.3f}s)")
        # 在 ThreadPoolExecutor 中，异常会被捕获并传递给 future
        return (word, False, response_time)

def run_single_thread_test():
    """
    单线程测试 - 使用 ThreadPoolExecutor 但只设置一个工作者

    展示 ThreadPoolExecutor 的灵活性：即使设置为单线程，
    也能获得更好的异常处理和结果管理
    """
    print("--- 开始单线程测试 (ThreadPoolExecutor, max_workers=1) ---")

    # 使用 ThreadPoolExecutor，但只设置一个工作者线程
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        # 记录开始时间
        start = time.time()

        # 提交所有任务到线程池
        # submit() 方法返回一个 Future 对象，代表异步执行的结果
        futures = [executor.submit(request_wiki_page, word) for word in words]

        # 收集结果
        results = []
        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()  # 获取任务结果，如果有异常会在这里抛出
                results.append(result)
            except Exception as e:
                print(f"获取结果时发生异常: {e}")

        # 打印统计信息
        total_time = time.time() - start
        success_count = sum(1 for _, success, _ in results if success)
        avg_response_time = sum(rt for _, _, rt in results) / len(results) if results else 0

        print(f"单线程耗时: {total_time:.4f} 秒")
        print(f"成功请求: {success_count}/{len(words)}, 平均响应时间: {avg_response_time:.3f}s\n")

        return total_time, results

def run_multi_thread_test():
    """
    多线程测试 - 使用 ThreadPoolExecutor 设置多个工作者

    展示 ThreadPoolExecutor 的主要优势：
    1. 简洁的API - 无需手动创建和管理线程
    2. 自动负载均衡 - 任务会自动分配给可用的线程
    3. 更好的异常处理 - 异常会通过 Future 传递
    4. 资源自动管理 - with 语句确保资源清理
    """
    print("--- 开始多线程测试 (ThreadPoolExecutor, max_workers=2) ---")

    # 使用 ThreadPoolExecutor，设置2个工作者线程
    # max_workers 可以根据CPU核心数和任务类型调整
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        # 记录开始时间
        start = time.time()

        # 提交所有任务到线程池
        # ThreadPoolExecutor 会自动将任务分配给可用的工作线程
        futures = [executor.submit(request_wiki_page, word) for word in words]

        # 收集结果 - 使用 as_completed() 按完成顺序获取结果
        results = []
        completed_count = 0

        for future in concurrent.futures.as_completed(futures):
            completed_count += 1
            try:
                result = future.result()
                results.append(result)
                print(f"完成进度: {completed_count}/{len(words)}")
            except Exception as e:
                print(f"获取结果时发生异常: {e}")

        # 打印统计信息
        total_time = time.time() - start
        success_count = sum(1 for _, success, _ in results if success)
        avg_response_time = sum(rt for _, _, rt in results) / len(results) if results else 0

        print(f"多线程耗时: {total_time:.4f} 秒")
        print(f"成功请求: {success_count}/{len(words)}, 平均响应时间: {avg_response_time:.3f}s\n")

        return total_time, results

def run_different_pool_sizes():
    """
    测试不同线程池大小的性能表现

    这个函数展示了如何选择合适的线程池大小：
    - I/O密集型任务：可以设置更多线程
    - CPU密集型任务：通常设置为CPU核心数
    - 网络请求：通常设置较多线程，因为大部分时间在等待网络响应
    """
    print("--- 测试不同线程池大小的性能 ---")

    pool_sizes = [1, 2, 4, 8]  # 测试不同的线程池大小

    for pool_size in pool_sizes:
        print(f"测试线程池大小: {pool_size}")

        with concurrent.futures.ThreadPoolExecutor(max_workers=pool_size) as executor:
            start = time.time()

            # 提交任务
            futures = [executor.submit(request_wiki_page, word) for word in words]

            # 等待所有任务完成
            results = []
            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    print(f"异常: {e}")

            total_time = time.time() - start
            success_count = sum(1 for _, success, _ in results if success)

            print(f"  耗时: {total_time:.4f}s, 成功率: {success_count}/{len(words)}")

    print()

def demonstrate_future_features():
    """
    演示 Future 对象的高级特性

    Future 对象提供了丰富的功能：
    - result() - 获取结果（阻塞直到完成）
    - done() - 检查是否完成
    - cancel() - 取消任务（如果还未开始）
    - add_done_callback() - 添加完成回调
    """
    print("--- 演示 Future 对象的高级特性 ---")

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        # 提交一些任务
        futures = []

        for i, word in enumerate(words[:4]):  # 只测试前4个
            future = executor.submit(request_wiki_page, word)
            futures.append(future)

            # 检查任务状态
            print(f"任务 {word} 状态: {'已完成' if future.done() else '进行中'}")

        # 等待一段时间后再次检查
        time.sleep(1)
        print("\n等待1秒后的任务状态:")
        for i, (future, word) in enumerate(zip(futures, words[:4])):
            print(f"任务 {word} 状态: {'已完成' if future.done() else '进行中'}")

        # 添加完成回调
        def completion_callback(future):
            try:
                result = future.result()
                print(f"回调: 任务 {result[0]} 完成")
            except Exception as e:
                print(f"回调: 任务失败 - {e}")

        # 为剩余任务添加回调
        for word in words[4:]:
            future = executor.submit(request_wiki_page, word)
            future.add_done_callback(completion_callback)

        # 等待所有任务完成
        for future in futures:
            try:
                result = future.result(timeout=10)  # 设置超时
                print(f"获取结果: {result[0]} - 成功")
            except concurrent.futures.TimeoutError:
                print("任务超时")
            except Exception as e:
                print(f"任务异常: {e}")

    print()

def main():
    """
    主函数 - 执行所有测试

    这个函数将运行所有测试，展示 ThreadPoolExecutor 的各种用法：
    1. 基本的单线程和多线程对比
    2. 不同线程池大小的性能测试
    3. Future 对象的高级特性演示
    """
    print("=" * 60)
    print("ThreadPoolExecutor 网络请求性能测试")
    print("基于 threading_1.py 改写，展示现代Python并发编程")
    print("=" * 60)
    print()

    # 基本性能对比测试
    single_time, single_results = run_single_thread_test()
    multi_time, multi_results = run_multi_thread_test()

    # 计算性能提升
    if multi_time > 0:
        speedup = single_time / multi_time
        print(f"性能提升: {speedup:.2f}x (多线程比单线程快 {speedup:.1f} 倍)")

    print()

    # 测试不同线程池大小
    run_different_pool_sizes()

    # 演示Future特性
    demonstrate_future_features()

    # 总结
    print("=" * 60)
    print("ThreadPoolExecutor 优势总结:")
    print("1. 简洁的API - 无需手动管理线程生命周期")
    print("2. 自动负载均衡 - 任务自动分配给可用线程")
    print("3. 更好的异常处理 - 异常通过Future对象传递")
    print("4. 资源自动管理 - with语句确保资源清理")
    print("5. 灵活的配置 - 可轻松调整线程池大小")
    print("6. 丰富的功能 - Future对象提供多种控制和查询方法")
    print("=" * 60)

if __name__ == "__main__":
    main()