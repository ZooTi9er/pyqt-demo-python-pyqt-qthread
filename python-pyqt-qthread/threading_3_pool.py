from time import sleep, time
from concurrent import futures

# 记录开始时间
start_time = time()

# 定义一个函数，模拟下载图片，耗时1秒
def download_img(url):
    """
    模拟下载图片的函数，通过休眠1秒来代表下载过程。
    """
    sleep(1)
    return f'Image {url} download complete'

# 使用线程池执行器来并发下载图片
with futures.ThreadPoolExecutor() as executor:
    # urls 是一个从0到9的数字序列，将作为参数传递给 download_img 函数
    urls = range(10)
    # executor.map 会为 urls 中的每个元素启动一个线程来执行 download_img 函数
    # 它会返回一个迭代器，按顺序包含每个任务的返回结果
    results = executor.map(download_img, urls)
    
    # 遍历并打印每个下载任务的结果
    for result in results:
        print(result)

# 记录结束时间
end_time = time()

# 打印总耗时，格式化为两位小数
print(f'Elapsed time: {end_time - start_time:.2f}s')