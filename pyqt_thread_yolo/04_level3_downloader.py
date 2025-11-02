#!/usr/bin/env python3
"""
04_level3_downloader.py
多线程文件下载器（实用案例）

这个程序演示了一个实际的多线程应用场景：
同时下载多个文件，提高整体下载效率。
"""

import threading
import time
import random
import os
from urllib.parse import urlparse

def download_file(url, save_dir="./downloads"):
    """下载单个文件（模拟）"""
    try:
        start_time = time.time()

        # 创建下载目录
        os.makedirs(save_dir, exist_ok=True)

        # 解析文件名
        filename = os.path.basename(urlparse(url).path)
        if not filename:
            filename = f"download_{int(time.time())}.txt"

        print(f"[线程 {threading.current_thread().ident}] 开始下载: {filename}")

        # 模拟下载过程（实际使用urllib.request下载真实文件）
        download_time = random.uniform(0.5, 2.0)
        time.sleep(download_time)

        # 创建模拟文件
        filepath = os.path.join(save_dir, filename)
        with open(filepath, 'w') as f:
            f.write(f"模拟下载内容 from {url}\n")
            f.write(f"下载时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"下载线程: {threading.current_thread().ident}\n")

        elapsed = time.time() - start_time
        print(f"[线程 {threading.current_thread().ident}] 下载完成: {filename} (耗时 {elapsed:.2f}s)")

        return filepath

    except Exception as e:
        print(f"[线程 {threading.current_thread().ident}] 下载失败 {url}: {e}")
        return None

def main():
    """主函数：管理多个下载任务"""
    print("=== 多线程文件下载器演示 ===")

    # 模拟下载列表
    download_urls = [
        "https://example.com/file1.pdf",
        "https://example.com/image2.jpg",
        "https://example.com/data3.csv",
        "https://example.com/report4.docx",
        "https://example.com/video5.mp4",
        "https://example.com/archive6.zip"
    ]

    print(f"准备下载 {len(download_urls)} 个文件...\n")

    # 创建并启动下载线程
    threads = []
    start_time = time.time()

    for i, url in enumerate(download_urls, 1):
        thread = threading.Thread(target=download_file, args=(url,))
        threads.append(thread)
        thread.start()
        print(f"启动下载任务 {i}/{len(download_urls)}")

    print(f"\n{len(threads)} 个下载任务已启动，主线程等待完成...")

    # 等待所有下载完成
    for i, thread in enumerate(threads):
        thread.join()
        print(f"下载任务 {i+1} 已完成")

    total_time = time.time() - start_time
    print(f"\n=== 下载完成 ===")
    print(f"总耗时: {total_time:.2f} 秒")
    print(f"平均每个文件: {total_time/len(download_urls):.2f} 秒")
    print(f"下载文件保存在: ./downloads/ 目录")

    # 列出下载的文件
    if os.path.exists("./downloads"):
        files = os.listdir("./downloads")
        print(f"实际下载文件数: {len(files)}")
        for file in files[:5]:  # 只显示前5个
            print(f"  - {file}")
        if len(files) > 5:
            print(f"  ... 还有 {len(files) - 5} 个文件")

    print("\n=== 关键概念 ===")
    print("1. 线程池概念 - 同时管理多个下载任务")
    print("2. 资源管理 - 创建下载目录和管理文件")
    print("3. 错误处理 - 处理下载失败的情况")
    print("4. 性能统计 - 计算下载效率")

if __name__ == "__main__":
    main()