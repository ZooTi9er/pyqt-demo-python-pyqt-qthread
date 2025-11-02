# Python多进程编程实验大纲

```mermaid
graph TD
    A[实验1: 多进程基础] --> B[实验2: 进程通信]
    B --> C[实验3: 进程池]
    C --> D[实验4: 共享内存]
    D --> E[实验5: 综合应用]
```

## 实验1：多进程基础
**实验目标**  
1. 掌握Process类的基本使用  
2. 理解并行与并发的区别  

**核心知识点**  
- 进程生命周期管理  
- start()与join()方法  

```python
from multiprocessing import Process

def task1():
    print("执行任务1")

def task2():
    print("执行任务2")

if __name__ == '__main__':
    p1 = Process(target=task1)
    p2 = Process(target=task2)
    p1.start()
    p2.start()
    p1.join()
    p2.join()
```

**思考题**  
1. 如何获取子进程的退出状态码？  
2. daemon进程有何特点？

---

## 实验2：进程间通信（使用Queue）
**实验目标**  
1. 实现进程间安全数据传递  
2. 理解生产-消费者模式  

**核心知识点**  
- multiprocessing.Queue特性  
- put_nowait()/get_nowait()方法  

```python
from multiprocessing import Process, Queue

def producer(q):
    for i in range(5):
        q.put(f'数据-{i}')

def consumer(q):
    while True:
        item = q.get()
        if item is None: break
        print(f'消费: {item}')

if __name__ == '__main__':
    q = Queue()
    p1 = Process(target=producer, args=(q,))
    p2 = Process(target=consumer, args=(q,))
    p1.start()
    p2.start()
    p1.join()
    q.put(None)  # 终止信号
    p2.join()
```

**思考题**  
1. Queue与Pipe的使用场景差异？  
2. 如何防止队列阻塞？

---

## 实验3：进程池应用
**实验目标**  
1. 掌握进程池的任务分配机制  
2. 比较同步与异步执行效率  

**核心知识点**  
- Pool.map()批量任务处理  
- apply_async()异步执行  

```python
from multiprocessing import Pool
import time

def is_prime(n):
    # 素数判断逻辑
    ...

if __name__ == '__main__':
    numbers = range(100000, 101000)
    
    with Pool(4) as pool:
        # 同步执行
        start = time.time()
        pool.map(is_prime, numbers)
        print(f"同步耗时: {time.time()-start:.2f}s")

        # 异步执行
        start = time.time()
        results = [pool.apply_async(is_prime, (n,)) for n in numbers]
        [res.get() for res in results]
        print(f"异步耗时: {time.time()-start:.2f}s")
```

**思考题**  
1. 如何动态调整进程池大小？  
2. 任务回调函数的使用场景？

---

## 实验4：共享内存与锁
**实验目标**  
1. 实现进程间数据共享  
2. 解决资源竞争问题  

**核心知识点**  
- Value/Array共享内存  
- Lock同步机制  

```python
from multiprocessing import Process, Value, Array, Lock

def increment(shared_num, lock):
    for _ in range(100000):
        with lock:
            shared_num.value += 1

if __name__ == '__main__':
    counter = Value('i', 0)
    lock = Lock()
    processes = []

    for _ in range(4):
        p = Process(target=increment, args=(counter, lock))
        processes.append(p)
        p.start()

    for p in processes:
        p.join()

    print(f"最终值: {counter.value}")  # 正确值应为400000
```

**思考题**  
1. 共享内存与Manager的区别？  
2. 死锁发生的条件及预防措施？

---

## 实验5：综合应用-日志分析
**实验目标**  
1. 整合队列、进程池、锁机制  
2. 实现高效并行数据处理  

**设计需求**  
- 生产者：读取日志文件到队列  
- 消费者：统计IP出现频率  
- 结果汇总：显示TOP 10 IP  

```python
# 代码框架留空供学生实现
def file_reader(q, path):
    # 实现文件读取逻辑
    pass

def ip_counter(q, result_dict, lock):
    # 实现统计逻辑
    pass

if __name__ == '__main__':
    # 主进程搭建处理框架
    pass
```

**思考题**  
1. 如何实现动态任务分配？  
2. 怎样避免结果汇总时的性能瓶颈？