# PyQt QThread 教学示例

根据 `pyqt_qthread.md` 文档创建的完整 PyQt 多线程教学代码示例。

## 📁 项目结构

```
pyqt_Qthread/
├── demo_1_basic.py              # 基础计数示例 (示例1)
├── demo_2_and_3_extended.py    # 扩展示例 (示例2&3)
├── test_examples.py             # 完整测试脚本
├── verify_examples.py           # 快速验证脚本
├── README.md                    # 项目说明 (本文件)
└── pyqt_qthread.md             # 原始教学文档
```

## 🚀 快速开始

### 环境要求

- Python 3.8+ (当前: 3.10.16)
- PyQt5 >= 5.15.0 (当前: 5.15.11)
- requests >= 2.32.5 (用于网络下载示例)
- uv 包管理器

### 安装依赖

```bash
# 如果已有虚拟环境，直接激活
cd /Users/zhewu/other/pyqt_demo/pyqt_thread_yolo
source .venv/bin/activate

# 或使用uv管理
uv pip install PyQt5 requests
```

### 运行示例

```bash
# 基础示例 - 计数任务
uv run python demo_1_basic.py

# 扩展示例 - 下载和计算任务
uv run python demo_2_and_3_extended.py

# 验证代码正确性
uv run python verify_examples.py

# 运行完整测试套件
uv run python test_examples.py
```

## 📖 示例说明

### 示例 1: `demo_1_basic.py` - 基础计数任务

**学习目标**: 掌握 QThread 基础用法和 Worker 模式

**功能特点**:
- ✅ 展示正确的 `moveToThread` 模式
- ✅ 实时进度更新 (1-100计数)
- ✅ 信号槽通信机制
- ✅ 优雅的线程停止功能
- ✅ 资源管理和清理

**核心组件**:
```python
class Worker(QObject):              # 工作者对象
    progress = pyqtSignal(int)     # 进度信号
    finished = pyqtSignal()        # 完成信号

class MainWindow(QMainWindow):     # 主窗口
    # UI管理和线程生命周期控制
```

**使用场景**: 适合学习 QThread 基础概念和 Worker 模式

---

### 示例 2&3: `demo_2_and_3_extended.py` - 多任务类型扩展

**学习目标**: 掌握不同类型任务的处理和错误处理

**功能特点**:
- ✅ I/O密集型任务 (网络下载)
- ✅ CPU密集型任务 (素数计算)
- ✅ 统一的任务启动框架
- ✅ 完善的错误处理机制
- ✅ 代码复用设计
- ✅ 资源管理优化

**核心组件**:
```python
class DownloadWorker(QObject):       # 下载工作者
    # I/O密集型任务处理

class CalculationWorker(QObject):   # 计算工作者
    # CPU密集型任务处理

class MainWindow(QMainWindow):      # 主窗口
    # 多任务管理和调度
```

**使用场景**: 适合学习实际应用中的任务分类和错误处理

---

## 🧪 测试验证

### 快速验证
```bash
uv run python verify_examples.py
```

验证内容:
- ✅ 环境依赖检查
- ✅ 代码语法正确性
- ✅ 类结构完整性
- ✅ PyQt 信号槽系统

### 完整测试
```bash
uv run python test_examples.py
```

测试内容:
- ✅ 基础功能验证
- ✅ GUI程序启动测试
- ✅ Worker逻辑验证
- ✅ 交互式测试指导

## 📚 核心概念

### QThread 正确使用模式

**推荐: `moveToThread` 模式**
```python
# 1. 创建工作者对象
worker = Worker()

# 2. 创建线程对象
thread = QThread()

# 3. 将工作者移到线程
worker.moveToThread(thread)

# 4. 连接信号槽
thread.started.connect(worker.run_task)
worker.finished.connect(thread.quit)

# 5. 启动线程
thread.start()
```

### 线程安全通信

**信号槽机制**
```python
# 工作者发射信号 (工作线程)
self.progress.emit(value)
self.finished.emit()
self.error.emit(message)

# 主窗口接收信号 (主线程)
worker.progress.connect(self.update_progress)
worker.finished.connect(self.task_finished)
worker.error.connect(self.task_error)
```

### 资源管理

**优雅清理**
```python
# 自动清理
worker.finished.connect(worker.deleteLater)
thread.finished.connect(thread.deleteLater)

# 手动清理 (窗口关闭时)
def closeEvent(self, event):
    if self.thread and self.thread.isRunning():
        self.thread.quit()
        self.thread.wait()
    super().closeEvent(event)
```

## 🎯 学习路径

### 初学者 (30分钟)
1. 阅读教学文档 `pyqt_qthread.md`
2. 运行 `demo_1_basic.py` 体验基础功能
3. 修改计数速度和范围，观察效果
4. 尝试添加新的进度信号

### 进阶开发者 (45分钟)
1. 运行 `demo_2_and_3_extended.py`
2. 对比 I/O 和 CPU 任务的区别
3. 分析 `start_generic_task` 设计模式
4. 尝试添加新的任务类型

### 专业应用 (60分钟)
1. 研究错误处理机制
2. 分析资源管理策略
3. 测试高并发场景
4. 集成到实际项目中

## 🔧 故障排除

### 常见问题

**Q: 程序启动后无响应**
- A: 检查是否在主线程中执行耗时操作，确保使用 `moveToThread`

**Q: 信号槽连接失败**
- A: 确保工作者继承自 `QObject`，并使用正确的信号槽语法

**Q: 线程无法正常退出**
- A: 检查是否正确连接 `finished` 信号到 `quit` 槽

**Q: 内存泄漏**
- A: 确保连接 `deleteLater` 信号，正确清理线程引用

### 调试技巧

1. **添加调试输出**
```python
print(f"[{QThread.currentThreadId()}] 任务开始")
```

2. **检查线程状态**
```python
print(f"线程运行状态: {thread.isRunning()}")
```

3. **监控信号连接**
```python
print(f"信号连接数: {worker.receivers(worker.finished)}")
```

## 📈 性能优化

### 最佳实践

1. **避免频繁的UI更新**
   - 使用定时器批量更新
   - 限制最大更新频率

2. **合理设置任务粒度**
   - 避免过于频繁的进度报告
   - 平衡响应性和性能

3. **内存管理**
   - 及时断开信号连接
   - 使用弱引用避免循环引用

4. **错误恢复**
   - 实现重试机制
   - 提供详细的错误信息

## 🤝 贡献指南

### 代码规范

- 使用类型提示
- 遵循 PEP 8 风格
- 添加详细的文档字符串
- 包含适当的错误处理

### 提交新示例

1. 创建新的示例文件
2. 更新验证脚本
3. 添加测试用例
4. 更新文档说明

## 📄 许可证

本项目仅用于教学目的，可自由使用和修改。

## 🔗 相关资源

- [PyQt5 官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
- [Qt 线程和并发编程](https://doc.qt.io/qt-6/thread-basics.html)
- [Python threading 模块](https://docs.python.org/3/library/threading.html)

---

**创建时间**: 2025-10-22
**基于文档**: pyqt_qthread.md
**验证状态**: ✅ 全部通过
**环境**: Python 3.10.16 + PyQt5 5.15.11 + uv