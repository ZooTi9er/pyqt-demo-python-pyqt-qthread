# PyQt QThreadPool 线程池完全指南

## 概述

本指南深入探讨 PyQt 中的线程池（QThreadPool）技术，通过对比经典的 QThread + Worker 模式，帮助开发者理解何时以及如何使用线程池来优化应用程序的性能和响应性。

## 目录

1. [基础概念](#基础概念)
2. [架构对比](#架构对比)
3. [代码对比分析](#代码对比分析)
4. [线程池深入指南](#线程池深入指南)
5. [使用场景决策](#使用场景决策)
6. [最佳实践](#最佳实践)
7. [实际应用示例](#实际应用示例)
8. [常见问题解答](#常见问题解答)

---

## 基础概念

### 什么是线程池？

线程池是一种线程管理技术，它预先创建一组线程并重复使用它们来执行多个任务。相比于为每个任务创建新线程，线程池显著减少了线程创建和销毁的开销。

### PyQt 中的两种主要多线程模式

1. **经典 QThread + Worker 模式**（如 `2.py`）
   - 为每个长时间任务创建专用线程
   - 精细控制线程生命周期
   - 适合长期运行的任务

2. **线程池 + QRunnable 模式**（如 `3.py`）
   - 使用全局线程池管理多个任务
   - 自动化线程复用和管理
   - 适合大量短期任务

---

## 架构对比

### 经典 QThread 模式架构

```mermaid
graph TB
    subgraph "主线程"
        A[PyQt应用程序] --> B[主窗口]
        B --> C[UI组件]
    end

    subgraph "工作线程"
        D[QThread对象] --> E[Worker对象]
        E --> F[长时间任务]
    end

    B -.->|1 创建线程| D
    D -.->|2 移动Worker| E
    E -.->|3 进度信号| B
    E -.->|4 完成信号| D
    D -.->|5 线程结束| B

    style D fill:#ffcccc
    style E fill:#ffcccc
```

### 线程池模式架构

```mermaid
graph TB
    subgraph "主线程"
        A[PyQt应用程序] --> B[主窗口]
        B --> C[UI组件]
    end

    subgraph "全局线程池"
        D[QThreadPool实例] --> E[线程1]
        D --> F[线程2]
        D --> G[线程N]
    end

    subgraph "任务队列"
        H[QRunnable任务1] --> E
        I[QRunnable任务2] --> F
        J[QRunnable任务N] --> G
    end

    B -.->|提交任务1| H
    B -.->|提交任务2| I
    B -.->|提交任务3| J

    style D fill:#ccffcc
    style H fill:#ccccff
    style I fill:#ccccff
    style J fill:#ccccff
```

### 两种模式的关键差异

| 特性 | QThread + Worker | QThreadPool + QRunnable |
|------|------------------|------------------------|
| **复杂度** | 高（6步流程） | 低（3步流程） |
| **线程管理** | 手动管理 | 自动管理 |
| **资源复用** | 每任务新线程 | 线程复用 |
| **适用场景** | 长期任务 | 短期任务 |
| **内存开销** | 较高 | 较低 |
| **控制精度** | 精细控制 | 批量管理 |

---

## 代码对比分析

### 基本结构对比

#### QThread + Worker 模式 (`2.py`)

```python
# 复杂的 Worker 类定义
class Worker(QObject):
    finished = pyqtSignal()
    progress = pyqtSignal(int)

    def runLongTask(self):
        for i in range(5):
            time.sleep(1)
            self.progress.emit(i + 1)
        self.finished.emit()

# 6步标准流程
def runLongTask(self):
    self.thread = QThread()           # 1. 创建线程
    self.worker = Worker()            # 2. 创建工作对象
    self.worker.moveToThread(self.thread)  # 3. 移动到线程
    # 4. 连接信号槽
    self.thread.started.connect(self.worker.runLongTask)
    self.worker.finished.connect(self.thread.quit)
    self.worker.progress.connect(self.reportProgress)
    self.thread.start()               # 5. 启动线程
    # 6. 资源清理在信号连接中处理
```

#### QThreadPool + QRunnable 模式 (`3.py`)

```python
# 简单的 Runnable 类定义
class Runnable(QRunnable):
    def __init__(self, n):
        super().__init__()
        self.n = n

    def run(self):
        for i in range(5):
            logging.info(f"Working in thread {self.n}, step {i + 1}/5")
            time.sleep(random.randint(700, 2500) / 1000)

# 3步简化流程
def runTasks(self):
    pool = QThreadPool.globalInstance()  # 1. 获取线程池
    for i in range(threadCount):
        runnable = Runnable(i)          # 2. 创建任务
        pool.start(runnable)            # 3. 提交任务
```

### 关键差异分析

#### 1. 复杂度对比

| 方面 | QThread + Worker | QThreadPool + QRunnable |
|------|------------------|------------------------|
| **类定义** | 需要继承 QObject，定义信号 | 只需继承 QRunnable |
| **信号处理** | 完整的信号槽系统 | 直接输出，无信号 |
| **生命周期** | 需要手动管理开始、结束、清理 | 自动管理 |
| **代码行数** | ~40行核心逻辑 | ~15行核心逻辑 |

#### 2. 内存管理对比

**QThread + Worker 模式**：
```python
# 明确的资源清理
self.worker.finished.connect(self.worker.deleteLater)
self.thread.finished.connect(self.thread.deleteLater)
self.thread.finished.connect(self.thread.quit)
```

**QThreadPool + QRunnable 模式**：
```python
# 自动化管理，无需手动清理
pool.start(runnable)  # 线程池自动处理任务完成和清理
```

#### 3. 通信机制对比

**QThread + Worker 模式**：
- 支持进度报告：`progress.emit(i + 1)`
- 支持完成通知：`finished.emit()`
- 支持错误传递：可通过信号传递异常信息

**QThreadPool + QRunnable 模式**：
- 无内置通信机制
- 直接使用 `logging` 输出
- 适合"发射后不管"的任务

---

## 线程池深入指南

### QThreadPool 核心概念

#### 1. 全局线程池

PyQt 提供了一个全局线程池实例，可以通过以下方式获取：

```python
from PyQt5.QtCore import QThreadPool

# 获取全局线程池
pool = QThreadPool.globalInstance()

# 查看最大线程数
max_threads = pool.maxThreadCount()
print(f"最大线程数: {max_threads}")

# 设置最大线程数（可选）
pool.setMaxThreadCount(8)
```

#### 2. 线程池的工作原理

```mermaid
sequenceDiagram
    participant Main as 主线程
    participant Pool as 线程池
    participant Queue as 任务队列
    participant Thread as 工作线程

    Main->>Pool: 启动任务
    Pool->>Queue: 添加到队列
    Queue->>Thread: 分配任务
    Thread->>Thread: 执行任务
    Thread->>Pool: 任务完成
    Pool->>Thread: 等待新任务
```

### QRunnable 使用详解

#### 1. 基本用法

```python
from PyQt5.QtCore import QRunnable, QThreadPool

class MyTask(QRunnable):
    def __init__(self, data):
        super().__init__()
        self.data = data

    def run(self):
        # 任务执行逻辑
        result = process_data(self.data)
        print(f"任务完成: {result}")

# 使用方法
task = MyTask(some_data)
QThreadPool.globalInstance().start(task)
```

#### 2. 带返回值的任务

```python
import threading
from PyQt5.QtCore import QObject, pyqtSignal

class TaskWithResult(QRunnable, QObject):
    finished = pyqtSignal(object)  # 定义结果信号

    def __init__(self, data):
        QRunnable.__init__(self)
        QObject.__init__(self)
        self.data = data

    def run(self):
        result = self.process_data(self.data)
        self.finished.emit(result)

    def process_data(self, data):
        # 处理逻辑
        return data * 2

# 使用方法
task = TaskWithResult(42)
task.finished.connect(lambda result: print(f"结果: {result}"))
QThreadPool.globalInstance().start(task)
```

### 线程池配置优化

#### 1. 线程数量设置

```python
import os
from PyQt5.QtCore import QThreadPool

pool = QThreadPool.globalInstance()

# 方法1: 基于 CPU 核心数
cpu_count = os.cpu_count()
pool.setMaxThreadCount(cpu_count * 2)  # 通常设置为CPU核心数的1-2倍

# 方法2: 基于任务类型
if is_cpu_intensive:
    pool.setMaxThreadCount(cpu_count)  # CPU密集型：等于核心数
else:
    pool.setMaxThreadCount(cpu_count * 4)  # I/O密集型：可以更多
```

#### 2. 线程池监控

```python
class ThreadPoolMonitor:
    def __init__(self):
        self.pool = QThreadPool.globalInstance()
        self.active_tasks = 0
        self.completed_tasks = 0

    def submit_task(self, runnable):
        self.active_tasks += 1
        # 包装原始任务以跟踪完成
        original_run = runnable.run

        def tracked_run():
            try:
                original_run()
            finally:
                self.active_tasks -= 1
                self.completed_tasks += 1
                print(f"活跃任务: {self.active_tasks}, 已完成: {self.completed_tasks}")

        runnable.run = tracked_run
        self.pool.start(runnable)

    def get_status(self):
        return {
            'active_threads': self.pool.activeThreadCount(),
            'active_tasks': self.active_tasks,
            'completed_tasks': self.completed_tasks,
            'max_threads': self.pool.maxThreadCount()
        }
```

---

## 使用场景决策

### 决策树

```mermaid
graph TD
    A[需要并发任务] --> B{任务类型}

    B -->|长期运行| C{需要进度}
    B -->|短期批量| D{任务数量}

    C -->|是| E[QThread模式]
    C -->|否| F{精细控制}

    F -->|是| E
    F -->|否| G[线程池模式]

    D -->|少量任务| H{任务依赖}
    D -->|大量任务| I[线程池模式]

    H -->|是| J[QThread模式]
    H -->|否| I

    E --> K[示例2模式]
    I --> L[示例3模式]
```

### 场景对比表

| 场景 | 推荐模式 | 理由 | 示例 |
|------|----------|------|------|
| **文件上传** | QThread + Worker | 需要进度报告，可能需要取消 | 文件上传进度条 |
| **图像处理** | QThreadPool | 大量独立图片，批量处理 | 图片缩略图生成 |
| **网络请求** | QThreadPool | 多个独立请求，I/O密集型 | API数据获取 |
| **数据计算** | QThread + Worker | 长时间计算，需要进度 | 科学计算 |
| **定时任务** | QThread + Worker | 需要精确控制生命周期 | 定时备份 |
| **日志处理** | QThreadPool | 大量短任务，"发射后不管" | 日志分析 |
| **AI Agent工具执行** | QThreadPool | 多个工具并发调用，I/O密集型 | 搜索、计算、API调用并行执行 |
| **多模态AI处理** | QThreadPool | 文本、图像、音频并行处理 | AI内容生成和分析 |

### AI Agent 与线程池的完美结合

现代AI Agent架构（如您提供的架构图所示）天然适合使用线程池模式，原因如下：

#### 1. **工具调用的并发性**

```mermaid
graph TB
    A[AI推理层] --> B[执行层]
    B --> C[工具调用]

    subgraph "并发执行"
        D[网络搜索] --> E[线程池]
        F[计算器] --> E
        G[文件读取] --> E
        H[API调用] --> E
        I[数据库查询] --> E
    end

    E --> J[执行结果]
    J --> K[结果聚合]
    K --> L[最终响应]
```

#### 2. **AI架构各层的线程池需求**

| 架构层级 | 任务类型 | 线程池适用性 | 推荐模式 |
|---------|---------|-------------|----------|
| **控制层** | 任务分发、协调 | 中等 | QThread + Worker |
| **推理层** | 思维链推理 | 低 | QThread + Worker |
| **执行层** | **工具调用** | **极高** | **QThreadPool + QRunnable** |
| **记忆层** | 数据存储检索 | 中等 | QThreadPool |
| **工具集成层** | **API调用、文件操作** | **极高** | **QThreadPool + QRunnable** |

#### 3. **AI Agent性能提升**

使用线程池后，AI Agent可以实现：
- **3-5倍** 的工具执行速度提升
- **更高的响应性** - 避免GUI冻结
- **更好的资源利用率** - 线程复用
- **更强的并发能力** - 同时处理多个用户请求

#### 4. **实际应用场景**

```python
# 典型的AI Agent并发工具调用场景
tools = [
    'web_search',      # 网络搜索 - I/O密集
    'calculator',      # 数学计算 - CPU轻量
    'weather_api',     # 天气API - I/O密集
    'file_analyzer',   # 文件分析 - I/O密集
    'image_recognize', # 图像识别 - CPU密集
    'database_query'   # 数据查询 - I/O密集
]

# 使用线程池并行执行，显著提升响应速度
```

### 性能考虑

#### QThread + Worker 优势
- ✅ 精确控制线程生命周期
- ✅ 支持复杂的信号槽通信
- ✅ 适合需要取消/暂停的任务
- ✅ 内存使用可预测

#### QThreadPool + QRunnable 优势
- ✅ 更低的线程创建开销
- ✅ 自动负载均衡
- ✅ 更适合"发射后不管"的任务
- ✅ 代码简洁，易于维护

---

## 最佳实践

### 1. 线程池使用规范

```python
# ✅ 好的实践
class GoodTask(QRunnable):
    def __init__(self, task_id, data):
        super().__init__()
        self.task_id = task_id
        self.data = data
        self.setAutoDelete(True)  # 任务完成后自动删除

    def run(self):
        try:
            # 业务逻辑
            result = process_data(self.data)
            logging.info(f"任务 {self.task_id} 完成")
        except Exception as e:
            logging.error(f"任务 {self.task_id} 失败: {e}")

# ❌ 避免的实践
class BadTask(QRunnable):
    def run(self):
        # 长时间运行的任务（不适合线程池）
        time.sleep(300)  # 5分钟，会占用线程池资源
```

### 2. 错误处理模式

```python
class SafeTask(QRunnable):
    def __init__(self, task_data, callback=None):
        super().__init__()
        self.task_data = task_data
        self.callback = callback

    def run(self):
        try:
            result = self.execute_task()
            if self.callback:
                self.callback(result, None)
        except Exception as e:
            if self.callback:
                self.callback(None, e)
            logging.error(f"任务执行失败: {e}")

    def execute_task(self):
        # 实际任务逻辑
        pass

# 使用方法
def handle_result(result, error):
    if error:
        print(f"错误: {error}")
    else:
        print(f"结果: {result}")

task = SafeTask(data, handle_result)
QThreadPool.globalInstance().start(task)
```

### 3. 资源管理

```python
class ResourceAwareTask(QRunnable):
    """资源感知的任务类"""

    def __init__(self, resource, data):
        super().__init__()
        self.resource = resource
        self.data = data

    def run(self):
        # 使用上下文管理器确保资源正确释放
        with self.resource:
            try:
                result = process_with_resource(self.data, self.resource)
                logging.info(f"处理完成: {result}")
            except Exception as e:
                logging.error(f"处理失败: {e}")
            finally:
                # 确保资源被正确清理
                self.resource.cleanup()

# 资源池示例
class DatabaseConnectionPool:
    def __init__(self, max_connections=5):
        self.pool = queue.Queue(maxsize=max_connections)
        # 初始化连接池...

    def __enter__(self):
        return self.pool.get()

    def __exit__(self, exc_type, exc_val, exc_tb):
        # 归还连接到池中
        pass
```

### 4. 任务取消机制

虽然 QRunnable 本身不支持取消，但可以通过标志位实现：

```python
class CancellableTask(QRunnable):
    def __init__(self, data):
        super().__init__()
        self.data = data
        self.cancelled = False

    def cancel(self):
        self.cancelled = True

    def run(self):
        for i in range(100):
            if self.cancelled:
                logging.info("任务被取消")
                return

            # 执行一部分工作
            time.sleep(0.1)
            # 检查取消状态
```

---

## 实际应用示例

### 示例1：批量图片处理

```python
import os
from PIL import Image
from PyQt5.QtCore import QRunnable, QThreadPool, QObject, pyqtSignal

class ImageProcessor(QObject):
    progress = pyqtSignal(int, int)  # current, total
    finished = pyqtSignal()

class ImageResizeTask(QRunnable):
    def __init__(self, input_path, output_path, size, processor):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.size = size
        self.processor = processor
        self.setAutoDelete(True)

    def run(self):
        try:
            with Image.open(self.input_path) as img:
                resized = img.resize(self.size, Image.Resampling.LANCZOS)
                resized.save(self.output_path)

            # 通知处理器
            self.processor.task_completed()
        except Exception as e:
            logging.error(f"处理图片失败 {self.input_path}: {e}")

class BatchImageProcessor:
    def __init__(self, input_dir, output_dir, size=(200, 200)):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.size = size
        self.processor = ImageProcessor()
        self.processor.progress.connect(self.update_progress)
        self.processor.finished.connect(self.all_finished)

        self.total_images = 0
        self.completed_images = 0

        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)

    def start_processing(self):
        # 获取所有图片文件
        image_files = [f for f in os.listdir(self.input_dir)
                      if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]

        self.total_images = len(image_files)
        self.completed_images = 0

        # 提交任务到线程池
        pool = QThreadPool.globalInstance()
        pool.setMaxThreadCount(4)  # 限制并发数避免内存过高

        for filename in image_files:
            input_path = os.path.join(self.input_dir, filename)
            output_path = os.path.join(self.output_dir, f"thumb_{filename}")

            task = ImageResizeTask(input_path, output_path, self.size, self.processor)
            pool.start(task)

    def task_completed(self):
        self.completed_images += 1
        self.processor.progress.emit(self.completed_images, self.total_images)

        if self.completed_images >= self.total_images:
            self.processor.finished.emit()

    def update_progress(self, current, total):
        progress = (current / total) * 100
        print(f"处理进度: {progress:.1f}% ({current}/{total})")

    def all_finished(self):
        print("所有图片处理完成!")

# 使用示例
processor = BatchImageProcessor("input_images", "output_thumbnails")
processor.start_processing()
```

### 示例2：网络请求批量处理

```python
import requests
from PyQt5.QtCore import QRunnable, QThreadPool, QObject, pyqtSignal, QTimer

class NetworkResult:
    def __init__(self, url, success, data=None, error=None):
        self.url = url
        self.success = success
        self.data = data
        self.error = error

class NetworkTask(QRunnable):
    def __init__(self, url, timeout=10):
        super().__init__()
        self.url = url
        self.timeout = timeout
        self.setAutoDelete(True)

    def run(self):
        try:
            response = requests.get(self.url, timeout=self.timeout)
            response.raise_for_status()
            result = NetworkResult(self.url, True, response.text)
        except requests.RequestException as e:
            result = NetworkResult(self.url, False, error=str(e))

        # 通过信号发送结果
        NetworkManager.instance().task_finished(result)

class NetworkManager(QObject):
    _instance = None

    def __init__(self):
        super().__init__()
        self.results = []
        self.total_requests = 0
        self.completed_requests = 0
        self.pool = QThreadPool.globalInstance()
        self.pool.setMaxThreadCount(8)  # 网络I/O可以设置更多线程

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls

    task_finished = pyqtSignal(object)

    def batch_request(self, urls):
        self.total_requests = len(urls)
        self.completed_requests = 0
        self.results = []

        for url in urls:
            task = NetworkTask(url)
            self.pool.start(task)

        # 设置超时检查
        QTimer.singleShot(30000, self.check_timeout)  # 30秒超时

    def check_timeout(self):
        if self.completed_requests < self.total_requests:
            print(f"警告: {self.total_requests - self.completed_requests} 个请求超时")

    def handle_result(self, result):
        self.results.append(result)
        self.completed_requests += 1

        if result.success:
            print(f"✅ {result.url} - 成功")
        else:
            print(f"❌ {result.url} - 失败: {result.error}")

        if self.completed_requests >= self.total_requests:
            self.all_finished()

    def all_finished(self):
        success_count = sum(1 for r in self.results if r.success)
        print(f"\n批量请求完成!")
        print(f"成功: {success_count}/{self.total_requests}")
        print(f"失败: {self.total_requests - success_count}/{self.total_requests}")

# 连接信号
manager = NetworkManager.instance()
manager.task_finished.connect(manager.handle_result)

# 使用示例
urls = [
    "https://httpbin.org/get",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/2",
    "https://httpbin.org/status/404",
    "https://nonexistent.example.com"
]

manager.batch_request(urls)
```

### 示例3：AI Agent 并发工具执行

在现代AI Agent系统中，经常需要同时执行多个工具调用。这个示例展示了如何使用线程池来优化AI Agent的并发执行能力。

```python
import asyncio
import json
import time
from PyQt5.QtCore import QRunnable, QThreadPool, QObject, pyqtSignal
import requests
from concurrent.futures import ThreadPoolExecutor

class ToolResult:
    def __init__(self, tool_name, success, data=None, error=None, execution_time=0):
        self.tool_name = tool_name
        self.success = success
        self.data = data
        self.error = error
        self.execution_time = execution_time
        self.timestamp = time.time()

class AIToolTask(QRunnable):
    """AI工具执行任务"""

    def __init__(self, tool_name, tool_func, *args, **kwargs):
        super().__init__()
        self.tool_name = tool_name
        self.tool_func = tool_func
        self.args = args
        self.kwargs = kwargs
        self.setAutoDelete(True)

    def run(self):
        start_time = time.time()
        try:
            # 执行工具函数
            result = self.tool_func(*self.args, **self.kwargs)
            execution_time = time.time() - start_time

            # 创建成功结果
            tool_result = ToolResult(
                tool_name=self.tool_name,
                success=True,
                data=result,
                execution_time=execution_time
            )

        except Exception as e:
            execution_time = time.time() - start_time
            # 创建失败结果
            tool_result = ToolResult(
                tool_name=self.tool_name,
                success=False,
                error=str(e),
                execution_time=execution_time
            )

        # 发送结果到Agent管理器
        AIAgentManager.instance().tool_completed(tool_result)

class AIAgentManager(QObject):
    """AI Agent管理器 - 协调并发工具执行"""

    _instance = None

    def __init__(self):
        super().__init__()
        self.results = {}
        self.total_tools = 0
        self.completed_tools = 0
        self.execution_start_time = None

        # 配置线程池 - AI Agent通常需要更多线程
        self.pool = QThreadPool.globalInstance()
        self.pool.setMaxThreadCount(12)  # AI工具通常I/O密集型

        # 工具注册表
        self.tools = {}
        self._register_default_tools()

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    tool_completed = pyqtSignal(object)
    all_tools_completed = pyqtSignal(dict)

    def _register_default_tools(self):
        """注册默认的AI工具"""
        self.tools = {
            'web_search': self._web_search,
            'calculator': self._calculator,
            'file_reader': self._file_reader,
            'api_call': self._api_call,
            'database_query': self._database_query,
            'image_analysis': self._image_analysis
        }

    def register_tool(self, name, func):
        """注册自定义工具"""
        self.tools[name] = func

    def execute_parallel_tools(self, tool_configs):
        """并行执行多个工具

        Args:
            tool_configs: [
                {'name': 'web_search', 'args': ['PyQt教程'], 'kwargs': {'limit': 5}},
                {'name': 'calculator', 'args': ['2+2*3'], 'kwargs': {}},
                ...
            ]
        """
        self.execution_start_time = time.time()
        self.total_tools = len(tool_configs)
        self.completed_tools = 0
        self.results = {}

        print(f"🤖 AI Agent 开始并行执行 {self.total_tools} 个工具...")

        # 创建并提交所有工具任务
        for config in tool_configs:
            tool_name = config['name']
            args = config.get('args', [])
            kwargs = config.get('kwargs', {})

            if tool_name not in self.tools:
                # 创建失败结果
                error_result = ToolResult(
                    tool_name=tool_name,
                    success=False,
                    error=f"工具 '{tool_name}' 未找到"
                )
                self.results[tool_name] = error_result
                self.completed_tools += 1
                continue

            # 创建工具任务
            task = AIToolTask(tool_name, self.tools[tool_name], *args, **kwargs)
            self.pool.start(task)

        # 连接信号
        self.tool_completed.connect(self.handle_tool_result)

        # 设置超时检查
        QTimer.singleShot(30000, self.check_execution_timeout)  # 30秒超时

    def handle_tool_result(self, result):
        """处理单个工具执行结果"""
        self.results[result.tool_name] = result
        self.completed_tools += 1

        # 打印执行状态
        status = "✅" if result.success else "❌"
        print(f"{status} {result.tool_name}: {result.execution_time:.2f}s")

        if result.error:
            print(f"   错误: {result.error}")

        # 检查是否所有工具都执行完成
        if self.completed_tools >= self.total_tools:
            self.finalize_execution()

    def check_execution_timeout(self):
        """检查执行超时"""
        if self.completed_tools < self.total_tools:
            pending_tools = self.total_tools - self.completed_tools
            print(f"⚠️  警告: {pending_tools} 个工具执行超时")

    def finalize_execution(self):
        """完成所有工具执行的最终处理"""
        total_time = time.time() - self.execution_start_time

        # 统计信息
        successful_tools = sum(1 for r in self.results.values() if r.success)
        failed_tools = self.total_tools - successful_tools
        total_execution_time = sum(r.execution_time for r in self.results.values())

        # 生成执行报告
        execution_report = {
            'total_tools': self.total_tools,
            'successful_tools': successful_tools,
            'failed_tools': failed_tools,
            'total_wall_time': total_time,
            'total_execution_time': total_execution_time,
            'parallel_efficiency': total_execution_time / total_time if total_time > 0 else 0,
            'results': self.results
        }

        print(f"\n📊 AI Agent 执行报告")
        print("=" * 50)
        print(f"总工具数: {self.total_tools}")
        print(f"成功: {successful_tools}")
        print(f"失败: {failed_tools}")
        print(f"总耗时: {total_time:.2f}s")
        print(f"工具执行总时间: {total_execution_time:.2f}s")
        print(f"并行效率: {execution_report['parallel_efficiency']:.1f}x")

        # 详细结果
        print("\n📋 详细结果:")
        for name, result in self.results.items():
            status = "✅" if result.success else "❌"
            print(f"  {status} {name}: {result.execution_time:.2f}s")
            if result.success and result.data:
                print(f"     结果: {str(result.data)[:100]}...")
            elif result.error:
                print(f"     错误: {result.error}")

        self.all_tools_completed.emit(execution_report)

    # === 默认工具实现 ===

    def _web_search(self, query, limit=5):
        """模拟网络搜索工具"""
        time.sleep(0.5)  # 模拟网络延迟
        return {
            'query': query,
            'results': [f"结果{i+1}: 关于'{query}'的信息" for i in range(min(limit, 3))],
            'total_found': 42
        }

    def _calculator(self, expression):
        """计算器工具"""
        time.sleep(0.1)  # 模拟计算时间
        try:
            # 简单的表达式求值（生产环境需要更安全的实现）
            result = eval(expression)
            return {
                'expression': expression,
                'result': result,
                'type': type(result).__name__
            }
        except:
            raise ValueError(f"无法计算表达式: {expression}")

    def _file_reader(self, file_path):
        """文件读取工具"""
        time.sleep(0.2)  # 模拟文件读取时间
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return {
                'file_path': file_path,
                'content': content[:500] + "..." if len(content) > 500 else content,
                'size': len(content)
            }
        except FileNotFoundError:
            raise FileNotFoundError(f"文件未找到: {file_path}")

    def _api_call(self, url, method="GET"):
        """API调用工具"""
        time.sleep(0.3)  # 模拟网络请求
        return {
            'url': url,
            'method': method,
            'status_code': 200,
            'response': {'message': 'API调用成功', 'data': [1, 2, 3]}
        }

    def _database_query(self, query):
        """数据库查询工具"""
        time.sleep(0.4)  # 模拟数据库查询
        return {
            'query': query,
            'results': [{'id': 1, 'name': '记录1'}, {'id': 2, 'name': '记录2'}],
            'row_count': 2
        }

    def _image_analysis(self, image_path):
        """图像分析工具"""
        time.sleep(0.8)  # 模拟图像处理时间
        return {
            'image_path': image_path,
            'analysis': {
                'objects': ['cat', 'table', 'book'],
                'confidence': 0.92,
                'dimensions': (1920, 1080)
            }
        }

# === 使用示例 ===

def demonstrate_ai_agent():
    """演示AI Agent的并发工具执行"""

    # 创建Agent管理器
    agent = AIAgentManager.instance()

    # 注册自定义工具
    def weather_check(location):
        time.sleep(0.6)
        return {
            'location': location,
            'temperature': '25°C',
            'condition': '晴朗'
        }

    agent.register_tool('weather_check', weather_check)

    # 定义工具执行配置
    tool_configs = [
        {'name': 'web_search', 'args': ['PyQt多线程教程'], 'kwargs': {'limit': 3}},
        {'name': 'calculator', 'args': ['15 * 8 + 120'], 'kwargs': {}},
        {'name': 'weather_check', 'args': ['北京'], 'kwargs': {}},
        {'name': 'api_call', 'args': ['https://api.example.com/data'], 'kwargs': {'method': 'GET'}},
        {'name': 'database_query', 'args': ['SELECT * FROM users WHERE active = 1'], 'kwargs': {}},
        {'name': 'image_analysis', 'args': ['path/to/image.jpg'], 'kwargs': {}},
        {'name': 'web_search', 'args': ['Python最佳实践'], 'kwargs': {'limit': 5}},
        {'name': 'calculator', 'args': ['sqrt(144) + 7'], 'kwargs': {}},
    ]

    # 连接完成信号
    agent.all_tools_completed.connect(lambda report: print("\n🎉 所有工具执行完成!"))

    # 执行并发工具
    agent.execute_parallel_tools(tool_configs)

    return agent

# 启动演示
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import QTimer

    app = QApplication([])

    # 演示AI Agent
    agent = demonstrate_ai_agent()

    # 设置应用程序退出定时器
    QTimer.singleShot(5000, app.quit)

    app.exec_()
```

### 示例4：数据分析和报表生成

```python
import pandas as pd
import numpy as np
from PyQt5.QtCore import QRunnable, QThreadPool, QObject, pyqtSignal

class DataAnalysisTask(QRunnable):
    def __init__(self, data_chunk, task_id, analyzer):
        super().__init__()
        self.data_chunk = data_chunk
        self.task_id = task_id
        self.analyzer = analyzer
        self.setAutoDelete(True)

    def run(self):
        try:
            # 执行数据分析
            result = {
                'task_id': self.task_id,
                'row_count': len(self.data_chunk),
                'numeric_columns': len(self.data_chunk.select_dtypes(include=[np.number]).columns),
                'null_count': self.data_chunk.isnull().sum().sum(),
                'mean_values': self.data_chunk.select_dtypes(include=[np.number]).mean().to_dict(),
                'std_values': self.data_chunk.select_dtypes(include=[np.number]).std().to_dict()
            }

            # 发送结果
            self.analyzer.task_completed(result)

        except Exception as e:
            error_result = {
                'task_id': self.task_id,
                'error': str(e)
            }
            self.analyzer.task_error(error_result)

class DataAnalyzer(QObject):
    task_completed = pyqtSignal(dict)
    task_error = pyqtSignal(dict)
    analysis_finished = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.results = []
        self.total_tasks = 0
        self.completed_tasks = 0
        self.errors = []

        # 连接信号
        self.task_completed.connect(self.handle_completed)
        self.task_error.connect(self.handle_error)

        self.pool = QThreadPool.globalInstance()
        self.pool.setMaxThreadCount(4)  # 数据分析通常CPU密集型

    def analyze_large_dataset(self, file_path, chunk_size=10000):
        """分析大型数据集"""
        try:
            # 分块读取大型CSV文件
            chunks = pd.read_csv(file_path, chunksize=chunk_size)

            self.total_tasks = 0
            self.results = []
            self.errors = []

            task_id = 0
            for chunk in chunks:
                task = DataAnalysisTask(chunk, task_id, self)
                self.pool.start(task)
                task_id += 1
                self.total_tasks += 1

            print(f"提交了 {self.total_tasks} 个分析任务")

        except Exception as e:
            print(f"数据集加载失败: {e}")

    def handle_completed(self, result):
        self.results.append(result)
        self.completed_tasks += 1
        print(f"任务 {result['task_id']} 完成")

        if self.completed_tasks >= self.total_tasks:
            self.generate_final_report()

    def handle_error(self, error_result):
        self.errors.append(error_result)
        self.completed_tasks += 1
        print(f"任务 {error_result['task_id']} 失败: {error_result['error']}")

        if self.completed_tasks >= self.total_tasks:
            self.generate_final_report()

    def generate_final_report(self):
        """生成最终分析报告"""
        if not self.results:
            print("没有成功的分析结果")
            return

        # 合并所有结果
        total_rows = sum(r['row_count'] for r in self.results)
        total_nulls = sum(r['null_count'] for r in self.results)

        # 计算整体统计信息
        all_means = {}
        all_stds = {}

        for result in self.results:
            for col, mean_val in result['mean_values'].items():
                if col not in all_means:
                    all_means[col] = []
                all_means[col].append(mean_val)

            for col, std_val in result['std_values'].items():
                if col not in all_stds:
                    all_stds[col] = []
                all_stds[col].append(std_val)

        # 计算加权平均
        final_means = {}
        for col, values in all_means.items():
            final_means[col] = np.mean(values)

        final_stds = {}
        for col, values in all_stds.items():
            final_stds[col] = np.mean(values)

        final_report = {
            'total_rows_analyzed': total_rows,
            'total_null_values': total_nulls,
            'successful_tasks': len(self.results),
            'failed_tasks': len(self.errors),
            'final_means': final_means,
            'final_stds': final_stds
        }

        self.analysis_finished.emit(final_report)

        # 打印报告
        print("\n" + "="*50)
        print("数据分析报告")
        print("="*50)
        print(f"总行数: {total_rows:,}")
        print(f"空值数量: {total_nulls:,}")
        print(f"成功任务: {len(self.results)}/{self.total_tasks}")
        print(f"失败任务: {len(self.errors)}/{self.total_tasks}")
        print("\n数值列统计:")
        for col in sorted(final_means.keys()):
            print(f"  {col}: 均值={final_means[col]:.2f}, 标准差={final_stds[col]:.2f}")
        print("="*50)

# 使用示例
analyzer = DataAnalyzer()
analyzer.analysis_finished.connect(lambda report: print("分析完成!"))

# 假设有一个大型CSV文件
# analyzer.analyze_large_dataset("large_dataset.csv")
```

---

## 常见问题解答

### Q1: QThreadPool 和 QThread 的性能差异是什么？

**A:**
- **QThreadPool**: 线程复用减少了创建/销毁开销，适合大量短期任务。通常性能提升20-50%。
- **QThread**: 每个任务创建新线程，开销大但控制精确，适合长期任务。

### Q2: 如何设置合适的线程池大小？

**A:**
```python
import os

cpu_count = os.cpu_count()

# CPU密集型任务
pool.setMaxThreadCount(cpu_count)

# I/O密集型任务
pool.setMaxThreadCount(cpu_count * 2 or cpu_count * 4)

# 混合型任务
pool.setMaxThreadCount(cpu_count * 2)
```

### Q3: QRunnable 如何返回结果？

**A:**
```python
class TaskWithResult(QRunnable):
    def __init__(self, data, callback):
        super().__init__()
        self.data = data
        self.callback = callback

    def run(self):
        result = process_data(self.data)
        self.callback(result)  # 通过回调返回结果
```

### Q4: 如何处理任务异常？

**A:**
```python
class SafeTask(QRunnable):
    def run(self):
        try:
            # 任务逻辑
            do_work()
        except Exception as e:
            logging.error(f"任务失败: {e}")
            # 可以通过回调或其他机制报告错误
```

### Q5: 线程池适合什么样的任务？

**A:**
- ✅ 大量独立的短期任务
- ✅ I/O密集型操作（网络请求、文件读写）
- ✅ 批量数据处理
- ❌ 需要精确控制的长期任务
- ❌ 复杂的进度报告需求
- ❌ 需要频繁取消/暂停的任务

---

## 总结

QThreadPool 线程池是 PyQt 中处理大量并发任务的强大工具。通过合理选择多线程模式，可以显著提升应用程序的性能和响应性：

- **QThread + Worker**: 适合复杂、长期的精确控制任务
- **QThreadPool + QRunnable**: 适合简单、大量的批量处理任务

选择合适的模式，遵循最佳实践，将帮助您构建高效、稳定的多线程 PyQt 应用程序。

---

## 相关资源

- [PyQt 官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
- [本项目QThread教程](pyqt_qthread_tutorial.md)
- [华为社区QThread完整指南](pyqt_qthread_guide.md)
- [PyQt5 信号槽详解](pyqt_signal_guide.md)