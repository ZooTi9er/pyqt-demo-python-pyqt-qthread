import threading
import time
import requests

# 创建一个包含6个数字的列表，用于循环请求
words = list(range(6))

class Task(threading.Thread):
    """
    定义一个任务类，继承自 threading.Thread，用于执行网络请求。
    """
    def __init__(self, words):
        self.words = words
        self.total_word = 0  # 此变量在截图中未使用，予以保留
        super().__init__()

    def run(self):
        """
        线程启动时会执行此方法。
        """
        # 遍历分配给此线程的单词（这里是数字）
        for word in self.words:
            try:
                # 向维基百科发送一个GET请求
                requests.get(f"https://en.wikipedia.org/wiki/{word}")
                print(f"线程 {threading.current_thread().name} 成功请求: {word}")
            except requests.exceptions.RequestException as e:
                print(f"请求失败: {e}")

# --- 单线程测试 ---
print("--- 开始单线程测试 ---")
# 创建一个任务实例，包含所有 words
t = Task(words)

# 记录开始时间
start = time.time()
# 启动线程
t.start()
# 等待线程执行结束
t.join()

# 打印总耗时
print(f"单线程耗时: {time.time() - start:.4f} 秒\n")


# --- 多线程测试 ---
# 图像中的文字 “多线程对程序的提” 意指 “多线程对程序的提升”
print("--- 开始多线程测试 ---")
# 将任务列表分成两半
mid_point = len(words) // 2
# 为每一半任务创建一个线程实例
t1 = Task(words[:mid_point])
t2 = Task(words[mid_point:])

# 记录开始时间
start = time.time()
# 启动两个线程
t1.start()
t2.start()

# 等待两个线程都执行结束
t1.join()
t2.join()

# 打印总耗时
print(f"多线程耗时: {time.time() - start:.4f} 秒")