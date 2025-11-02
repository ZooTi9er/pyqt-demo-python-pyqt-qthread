# PyQt QThread 示例代码运行指南

本文档提供了 PyQt QThread 示例代码的详细运行说明和功能介绍。

## 📁 示例文件列表

1. **basic_qthread_example.py** - 基础 QThread 示例
2. **qthreadpool_example.py** - 线程池 (QThreadPool) 示例
3. **mutex_example.py** - 资源同步 (QMutex) 示例

---

## 🔧 环境要求

### 必需依赖
```bash
# 使用 pip 安装
pip install PyQt5

# 或使用 uv 安装
uv add PyQt5
```

### 系统要求
- Python 3.7+
- Windows / macOS / Linux

---

## 🚀 示例一：基础 QThread 示例

### 文件：`basic_qthread_example.py`

### 功能特点
- 演示 GUI 冻结问题
- 使用 QThread 解决冻结问题
- 信号槽基础通信
- 任务进度显示
- 任务取消功能

### 运行方法
```bash
cd mydocs
python basic_qthread_example.py
```

### 界面说明
运行后会显示两个窗口：

**左窗口 - 响应式示例（使用 QThread）**：
- 点击"点击我！"按钮可以正常计数
- 点击"开始长时间任务"按钮，GUI 保持响应
- 可以实时查看任务进度
- 支持取消正在运行的任务

**右窗口 - 冻结示例（主线程执行）**：
- ⚠️ 警告：点击红色按钮会导致 GUI 冻结 5 秒
- 用于对比展示无多线程的问题

### 学习要点
1. **Worker 类设计**：继承 QObject，包含任务逻辑
2. **信号槽连接**：线程启动、进度更新、任务完成
3. **资源清理**：正确的线程和对象生命周期管理
4. **错误处理**：异常捕获和优雅停止

---

## 🚀 示例二：线程池示例

### 文件：`qthreadpool_example.py`

### 功能特点
- 使用 QThreadPool 管理多个并发任务
- 模拟文件下载和图像处理任务
- 动态调整最大线程数
- 实时监控线程池状态
- 任务队列管理

### 运行方法
```bash
cd mydocs
python qthreadpool_example.py
```

### 界面组成

**线程池信息区**：
- 显示当前线程池状态
- 可调整最大线程数（1-32）

**下载任务管理**：
- 设置下载数量（1-10个任务）
- 开始/清理下载任务
- 实时进度显示

**图像处理任务管理**：
- 设置处理数量（1-8个任务）
- 开始/清理图像任务
- 不同类型的处理操作

**系统日志**：
- 实时显示任务执行日志
- 包含时间戳和线程信息

### 学习要点
1. **QRunnable 设计**：可重用的任务类
2. **线程池管理**：全局线程池的使用
3. **并发控制**：多任务并行执行
4. **资源优化**：线程重用和任务队列

### 实验建议
1. 尝试不同的最大线程数设置
2. 同时启动下载和图像处理任务
3. 观察任务执行顺序和资源利用

---

## 🚀 示例三：资源同步示例

### 文件：`mutex_example.py`

### 功能特点
- 模拟银行账户系统
- 演示竞态条件问题
- 使用 QMutex 保护共享资源
- 读写锁 (QReadWriteLock) 的使用
- 实时余额监控

### 运行方法
```bash
cd mydocs
python mutex_example.py
```

### 界面组成

**三个标签页**：

1. **无锁版本（有问题）**：
   - ⚠️ 存在竞态条件
   - 可能导致余额错误
   - 用于对比演示问题

2. **QMutex 互斥锁版本**：
   - ✅ 线程安全的实现
   - 使用互斥锁保护账户余额
   - 正确的交易处理

3. **QReadWriteLock 版本**：
   - 🔒 允许并发读取
   - 写操作需要独占访问
   - 提高读密集型场景性能

**共同功能**：
- 设置初始余额（100-10000元）
- 设置交易人数（2-10人）
- 实时交易历史记录
- 可选的余额监控
- 详细的系统日志

### 学习要点
1. **竞态条件**：理解并发访问问题
2. **互斥锁**：QMutex 的正确使用
3. **读写锁**：QReadWriteLock 的优势
4. **锁的粒度**：选择合适的锁策略
5. **死锁预防**：正确的锁释放

### 实验建议
1. 在无锁版本运行多次，观察余额异常
2. 对比三种锁的性能差异
3. 尝试不同的并发级别
4. 启用余额监控观察实时变化

---

## 🛠️ 代码结构说明

### 通用的设计模式

所有示例都遵循相似的设计模式：

```python
# 1. Worker 类 - 包含业务逻辑
class Worker(QObject):
    # 定义信号
    finished = pyqtSignal()
    progress = pyqtSignal(int)

    # 业务方法
    def run_task(self):
        # 执行任务
        pass

# 2. 主窗口类 - 管理 GUI 和线程
class MainWindow(QMainWindow):
    def start_task(self):
        # 创建线程和工作器
        thread = QThread()
        worker = Worker()
        worker.moveToThread(thread)

        # 连接信号槽
        thread.started.connect(worker.run_task)
        worker.finished.connect(self.on_finished)

        # 启动线程
        thread.start()
```

### 最佳实践要点

1. **线程安全**：
   - 只在主线程操作 GUI
   - 使用信号槽进行线程间通信
   - 避免共享可变状态

2. **资源管理**：
   - 正确清理线程对象
   - 使用 `deleteLater()` 避免内存泄漏
   - 实现优雅停止机制

3. **错误处理**：
   - 在工作线程中捕获异常
   - 通过信号传递错误信息
   - 实现重试机制

---

## 🔍 故障排除

### 常见问题

1. **ImportError: No module named 'PyQt5'**
   ```bash
   # 解决方案：安装 PyQt5
   pip install PyQt5
   ```

2. **程序启动后无响应**
   - 检查是否在主线程中执行了耗时操作
   - 确保正确使用了 QThread

3. **线程不结束**
   - 检查是否正确连接了 finished 信号
   - 确保调用了 thread.quit() 和 thread.wait()

4. **内存泄漏**
   - 确保使用了 deleteLater()
   - 检查信号槽连接是否正确断开

### 调试技巧

1. **启用日志输出**：
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. **使用线程名称**：
   ```python
   import threading
   print(f"当前线程: {threading.current_thread().name}")
   ```

3. **监控线程状态**：
   ```python
   print(f"线程运行状态: {thread.isRunning()}")
   ```

---

## 📚 扩展学习

### 相关文档
- [PyQt 官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
- [Qt QThread 文档](https://doc.qt.io/qt-5/qthread.html)
- [Python 多线程编程](https://realpython.com/intro-to-python-threading/)

### 进阶主题
1. **线程间数据共享**：队列、管道、共享内存
2. **高级同步原语**：条件变量、信号量
3. **性能优化**：线程池调优、CPU 绑定
4. **异步编程**：asyncio 与 PyQt 集成

---

**文档版本**: 1.0
**创建时间**: 2025-10-28
**作者**: Claude AI