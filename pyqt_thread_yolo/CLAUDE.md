# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个完整的 PyQt 多线程教学项目，采用渐进式学习设计，包含16个可执行的演示文件。项目从基础的多线程概念开始，逐步深入到企业级应用架构，特别针对 YOLO 等高性能算法的 GUI 集成场景进行了优化设计。

## 开发环境配置

### 环境要求
- Python 3.8+ (推荐 3.10+)
- PyQt5 >= 5.15.0
- NumPy >= 1.21.0
- uv 包管理器（推荐）或 pip

### 常用开发命令

#### 环境管理
```bash
# 创建虚拟环境（如果尚未创建）
uv venv .venv

# 激活虚拟环境
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# 同步项目依赖（推荐方式）
uv sync

# 手动安装依赖
uv pip install -r requirements.txt
```

#### 运行示例文件
```bash
# 推荐：快速开始（3分钟体验多线程魅力）
uv run 16_quick_start_thread.py

# 概念理解：生活化多线程比喻
uv run 01_concept_experiment.py

# 基础线程学习
uv run 02_level1_basic_thread.py
uv run 03_level2_parameters.py
uv run 04_level3_downloader.py

# 线程安全实践
uv run 05_race_condition_demo.py
uv run 06_thread_safe_counter.py

# 进阶实践
uv run 07_producer_consumer.py
uv run 08_log_analyzer.py
uv run 09_single_thread_signals.py

# 高级技术
uv run 10_thread_affinity_demo.py
uv run 11_multithreaded_gui.py
uv run 12_task_manager_system.py

# 调试和工具
uv run 13_debug_signals.py
uv run 14_memory_debug.py
uv run 15_basic_signal_slot.py

# 使用 Python 直接运行
python 16_quick_start_thread.py
```

#### 代码质量工具
```bash
# 代码格式化
uv run black .

# 代码检查
uv run flake8 *.py

# 类型检查
uv run mypy *.py
```

## 项目架构和学习路径

### 渐进式学习设计

项目采用认知科学的渐进式学习设计，包含六个阶段：

1. **认知建立阶段**：通过生活比喻理解线程概念
2. **基础掌握阶段**：Python threading 基础用法
3. **对比分析阶段**：threading vs QThread 本质差异
4. **技能迁移阶段**：从 threading 平滑过渡到 QThread
5. **信号槽机制**：PyQt 线程安全通信的核心
6. **综合实践阶段**：完整的项目级任务管理系统

### 核心文件组织

```
pyqt_thread_yolo/
├── 模块一：概念认知 (30-45分钟)
│   ├── 01_concept_experiment.py     # 概念对比实验
│   ├── 02_level1_basic_thread.py   # 基础线程创建
│   ├── 03_level2_parameters.py      # 带参数线程
│   ├── 04_level3_downloader.py      # 多线程下载器
│   ├── 05_race_condition_demo.py    # 竞态条件演示
│   └── 06_thread_safe_counter.py    # 线程安全计数器
│
├── 模块二：基础实践 (45-60分钟)
│   ├── 07_producer_consumer.py      # 生产者-消费者模式
│   ├── 08_log_analyzer.py          # 多线程日志分析器
│   └── 09_single_thread_signals.py  # 单线程信号槽
│
├── 模块三：技术迁移 (60-90分钟)
│   ├── 10_thread_affinity_demo.py  # 线程亲和性演示
│   ├── 11_multithreaded_gui.py     # 多线程GUI示例
│   ├── 12_task_manager_system.py  # 任务管理系统
│   ├── 13_debug_signals.py         # 信号调试工具
│   ├── 14_memory_debug.py          # 内存调试工具
│   ├── 15_basic_signal_slot.py     # 基础信号槽通信
│   └── 16_quick_start_thread.py    # 3分钟快速开始
│
├── pyproject.toml                  # UV 项目配置
├── requirements.txt               # 依赖管理
├── README.md                      # 用户说明（本文件）
├── test_examples.py               # 自动化测试脚本
└── pytq_thread_yolo.md           # 完整教学文档
```

## 核心概念和最佳实践

### PyQt 多线程"黄金规则"

✅ **推荐做法**
- 使用信号槽进行线程间通信
- 在工作线程中执行耗时任务
- 在主线程中更新 GUI
- 使用 `requestInterruption()` 优雅停止线程

❌ **禁止做法**
- 在工作线程中直接操作 GUI
- 强制终止线程 (`terminate()`)
- 共享非线程安全的资源

### 线程方案选择指南

| 场景 | 推荐方案 | 理由 |
|------|---------|------|
| 涉及 GUI 交互 | `QThread` | 线程安全的信号槽机制 |
| 纯后台计算 | `threading.Thread` | 轻量简单 |
| 大量短期任务 | `QRunnable` + `QThreadPool` | 线程池高效管理 |
| YOLO 实时推理 | `QThread` + 双队列 | 高性能数据流处理 |

### 标准工作线程模式

#### 1. 继承 QThread 模式（简单任务）
```python
class WorkerThread(QThread):
    # 信号定义
    progress_updated = pyqtSignal(int)
    task_finished = pyqtSignal(str)

    def __init__(self, task_name):
        super().__init__()
        self.task_name = task_name
        self._running = True

    def run(self):
        """在工作线程中执行耗时任务"""
        try:
            for i in range(steps):
                if not self._running:
                    break
                # 执行耗时操作
                result = heavy_operation()
                # 发射进度信号（线程安全）
                self.progress_updated.emit(i)

            self.task_finished.emit("任务完成")
        except Exception as e:
            # 错误处理
            pass

    def stop(self):
        """优雅停止线程"""
        self._running = False
        self.requestInterruption()
```

#### 2. moveToThread 模式（复杂任务）
```python
class Worker(QObject):
    # 信号定义
    progress_updated = pyqtSignal(int)
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()

    def do_work(self):
        """工作任务方法"""
        for i in range(100):
            if self.thread().isInterruptionRequested():
                break
            # 执行工作
            self.progress_updated.emit(i)
        self.finished.emit()

# 使用 moveToThread
thread = QThread()
worker = Worker()
worker.moveToThread(thread)
thread.started.connect(worker.do_work)
thread.start()
```

#### 3. 线程池模式（短期任务）
```python
class RunnableTask(QRunnable):
    def __init__(self, data):
        super().__init__()
        self.data = data

    def run(self):
        # 执行短期任务
        process_data(self.data)

# 使用线程池
thread_pool = QThreadPool()
task = RunnableTask(data)
thread_pool.start(task)
```

## 测试框架

### 自动化测试系统
项目包含完整的自动化测试系统 (`test_examples.py`)：

```bash
# 运行所有测试
uv run test_examples.py

# 测试内容包括：
- 环境检查（Python版本、PyQt5、NumPy）
- 语法检查（编译时错误检测）
- 导入检查（模块可加载性验证）
- 运行测试（无头模式GUI程序测试）
- 分类统计（基础/中级/高级示例成功率）
```

### 测试特点
- 支持无头模式运行 (`QT_QPA_PLATFORM=offscreen`)
- 自动进程管理和优雅终止
- 详细的错误诊断和故障排除指导
- 分类测试报告生成

## 学习路径建议

### 完全零基础（2-3小时）
```
01_concept_experiment.py → 02_level1_basic_thread.py → 03_level2_parameters.py
→ 04_level3_downloader.py → 16_quick_start_thread.py
```

### 有一定经验（1-2小时）
```
16_quick_start_thread.py → 10_thread_affinity_demo.py → 11_multithreaded_gui.py
→ 12_task_manager_system.py
```

### 专注于 YOLO 应用（30-60分钟）
```
16_quick_start_thread.py → 11_multithreaded_gui.py → 阅读完整文档 pytq_thread_yolo.md
```

## 调试和开发指南

### 多线程调试技巧
1. **日志记录**：使用 print 语句跟踪线程状态，设置线程名称便于识别
2. **信号监控**：使用 `13_debug_signals.py` 工具监控信号槽连接和传递
3. **内存监控**：使用 `14_memory_debug.py` 检测内存泄漏和对象生命周期
4. **进度追踪**：监控队列大小和资源使用情况

### 常见问题解决
```bash
# 环境问题
uv sync                    # 重新同步依赖
source .venv/bin/activate  # 重新激活环境

# GUI 显示问题
export QT_QPA_PLATFORM=xcb  # Linux 环境设置
export DISPLAY=:0          # 确保显示环境

# 测试验证
uv run test_examples.py    # 运行自动测试验证环境
```

## 开发注意事项

### 线程安全
- 使用 `QMetaObject.invokeMethod` 跨线程更新 UI
- 通过 `pyqtSignal` 和 `pyqtSlot` 进行线程间通信
- 避免在工作线程中直接操作 GUI 组件

### 资源管理
- 正确处理线程和进程的生命周期
- 使用 `deleteLater` 避免内存泄漏
- 在应用退出时清理所有后台任务

### 错误处理
- 在工作线程中捕获异常并通过信号传递
- 实现适当的错误恢复机制
- 记录详细的调试信息

## 项目特色

### 教学设计优秀
- 生活化比喻降低理解门槛
- 渐进式难度设计
- 理论与实践完美结合

### 代码质量高
- 所有文件经过测试验证
- 完整的错误处理机制
- 符合工业级代码标准

### 用户体验好
- 一键安装依赖
- 环境自动验证
- 详细的文档说明

### 实用性强
- 涵盖从基础到高级的全场景
- YOLO 集成实战案例
- 企业级应用架构参考

## 项目文档

### 核心文档
- `README.md` - 用户友好的使用说明和快速开始指南
- `pytq_thread_yolo.md` - 1000+行完整教学文档，涵盖理论基础到实战应用
- `CLAUDE.md` - 本文件，开发者指南

### 专项分析文档
- `pyqt_signal/` 目录 - PyQt 信号槽深度分析和架构演进文档
  - `pyqt_signal_softwarecode.md` - 从基础到企业级多线程架构演进分析
  - `pyqt_signal_class.md` - PyQt 信号槽技术演进深度解析

### 架构和总结文档
- `PROJECT_SUMMARY.md` - 项目完成情况和技术特色总结
- 各类架构图和 Mermaid 图表散布在文档中

## 技术栈

- **GUI 框架**: PyQt5 v5.15.0+
- **数值计算**: NumPy v1.21.0+
- **并发模型**: threading.Thread, QThread, QRunnable, QThreadPool
- **通信机制**: pyqtSignal/pyqtSlot, Queue, Event
- **包管理**: uv (现代化 Python 包管理器)
- **代码质量**: black, flake8, mypy
- **测试工具**: 自定义无头 GUI 测试框架